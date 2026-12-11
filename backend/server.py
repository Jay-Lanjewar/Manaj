import asyncio
import csv
import io
import os
import re
import time
import uuid
import logging
from collections import defaultdict, deque
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Literal, Optional

import requests
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field, field_validator
from pymongo import ASCENDING, DESCENDING, IndexModel, ReturnDocument
from pymongo.errors import DuplicateKeyError
from starlette.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

try:  # launched as `backend.server` (the default)
    from backend.clerk_auth import clerk_router, require_user
    from backend.notifier import notify_new_lead
    from backend.quote_pdf import build_quote_pdf
except ModuleNotFoundError:  # launched from inside backend/ as `server`
    from clerk_auth import clerk_router, require_user
    from notifier import notify_new_lead
    from quote_pdf import build_quote_pdf

from datetime import timedelta
from fastapi.responses import Response

client = AsyncIOMotorClient(os.environ['MONGO_URL'])
db = client[os.environ['DB_NAME']]

INDEXES: dict[str, list[IndexModel]] = {
    "leads": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("created_at", DESCENDING)], name="created_desc"),
        IndexModel([("status", ASCENDING)], name="status"),
        IndexModel([("source", ASCENDING)], name="source"),
    ],
    "quotes": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("lead_id", ASCENDING), ("created_at", DESCENDING)], name="lead_created"),
    ],
    "users": [IndexModel([("user_id", ASCENDING)], name="user_id", unique=True)],
}
_bg_tasks: set = set()


async def ensure_indexes() -> None:
    for collection, models in INDEXES.items():
        for model in models:
            try:
                await db[collection].create_indexes([model])
            except Exception as exc:
                logging.getLogger(__name__).error("ensure_indexes(%s.%s): %s", collection, model.document["name"], exc)


app = FastAPI()
api_router = APIRouter(prefix="/api")

# ---------- Roles (Clerk) ----------
ROLES = ["admin", "member"]
DEFAULT_ROLE = "member"
ENV = "live" if os.environ.get("CLERK_PUBLISHABLE_KEY", "").startswith("pk_live_") else "preview"


def effective_role(role) -> str:
    return role if role in ROLES else DEFAULT_ROLE


def _is_admin_email(user_id: str) -> bool:
    admins = {e.strip().lower() for e in os.environ.get("ADMIN_EMAIL", "").split(",") if e.strip()}
    r = requests.get(f"https://api.clerk.com/v1/users/{user_id}", timeout=10,
                     headers={"Authorization": f"Bearer {os.environ['CLERK_SECRET_KEY']}", "User-Agent": "emergent-app"})
    r.raise_for_status()
    return any(e["email_address"].lower() in admins and (e.get("verification") or {}).get("status") == "verified"
               for e in r.json()["email_addresses"])


async def current_member(user: dict = Depends(require_user)) -> dict:
    uid = user["user_id"]
    member = await db.users.find_one({"user_id": uid}, {"_id": 0})
    if member is None or not member.get("role"):
        role = "admin" if _is_admin_email(uid) else DEFAULT_ROLE
        await db.users.update_one({"user_id": uid, "role": {"$in": [None, ""]}}, {"$set": {"role": role}})
        try:
            member = await db.users.find_one_and_update({"user_id": uid}, {"$setOnInsert": {"user_id": uid, "role": role}},
                                                        upsert=True, projection={"_id": 0}, return_document=ReturnDocument.AFTER)
        except DuplicateKeyError:
            member = await db.users.find_one({"user_id": uid}, {"_id": 0})
    if member.get("env") != ENV:
        await db.users.update_one({"user_id": uid}, {"$set": {"env": ENV}})
    return {**member, "env": ENV, "role": effective_role(member["role"])}


async def require_admin(member: dict = Depends(current_member)) -> dict:
    if member["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")
    return member


# ---------- Models ----------
STATUSES = ["New", "Contacted", "Converted", "Closed"]
PHONE_RE = re.compile(r"^[0-9+()\-\s]{7,20}$")


class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    company: str = Field(default="", max_length=150)
    email: EmailStr
    phone: str = Field(default="", max_length=20)
    industry: str = Field(default="", max_length=100)
    product_interest: str = Field(default="", max_length=150)
    message: str = Field(default="", max_length=3000)
    gas_mixture: str = Field(default="", max_length=2000)
    source: Literal["Website", "Chatbot"] = "Website"
    website: str = ""  # honeypot

    @field_validator("name", "company", "industry", "product_interest", "message", "phone", "gas_mixture")
    @classmethod
    def strip(cls, v: str) -> str:
        return v.strip()

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        if v and not PHONE_RE.match(v):
            raise ValueError("Invalid phone number")
        return v


class Note(BaseModel):
    text: str
    at: str


class Lead(BaseModel):
    id: str
    name: str
    company: str = ""
    email: str
    phone: str = ""
    industry: str = ""
    product_interest: str = ""
    message: str = ""
    gas_mixture: str = ""
    source: str
    status: str = "New"
    notes: List[Note] = []
    created_at: str

    @classmethod
    def from_mongo(cls, doc: dict) -> "Lead":
        doc = dict(doc)
        doc.pop("_id", None)
        return cls(**doc)


class LeadUpdate(BaseModel):
    status: Optional[Literal["New", "Contacted", "Converted", "Closed"]] = None
    note: Optional[str] = Field(default=None, max_length=2000)


# ---------- Spam protection: simple per-IP rate limit ----------
_hits: dict[str, deque] = defaultdict(deque)
RATE_LIMIT, RATE_WINDOW = 5, 600


def _rate_limited(ip: str) -> bool:
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


@api_router.get("/")
async def root():
    return {"message": "Manaj Advanced Materials API"}


@api_router.post("/leads")
async def create_lead(body: LeadCreate, request: Request):
    if body.website:
        return {"ok": True}  # silently drop bots
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "")).split(",")[-1].strip()
    if _rate_limited(ip):
        raise HTTPException(status_code=429, detail="Too many enquiries. Please try again later.")
    lead = Lead(id=str(uuid.uuid4()), created_at=datetime.now(timezone.utc).isoformat(),
                **body.model_dump(exclude={"website"}))
    await db.leads.insert_one(lead.model_dump())
    task = asyncio.create_task(notify_new_lead(lead.model_dump()))
    _bg_tasks.add(task)
    task.add_done_callback(_bg_tasks.discard)
    return {"ok": True, "id": lead.id}


@api_router.get("/me")
async def me(member: dict = Depends(current_member)):
    return {"role": member["role"]}


def _lead_query(q: str, status: str, source: str) -> dict:
    query: dict = {}
    if status:
        query["status"] = status
    if source:
        query["source"] = source
    if q:
        rx = {"$regex": re.escape(q), "$options": "i"}
        query["$or"] = [{f: rx} for f in ["name", "company", "email", "phone", "industry", "product_interest", "message", "gas_mixture"]]
    return query


@api_router.get("/admin/leads")
async def list_leads(q: str = "", status: str = "", source: str = "", _: dict = Depends(require_admin)):
    docs = await db.leads.find(_lead_query(q, status, source), {"_id": 0}).sort("created_at", -1).to_list(2000)
    counts = {s: await db.leads.count_documents({"status": s}) for s in STATUSES}
    stats = {"total": await db.leads.count_documents({}), **{s.lower(): c for s, c in counts.items()}}
    return {"leads": [Lead.from_mongo(d).model_dump() for d in docs], "stats": stats}


@api_router.patch("/admin/leads/{lead_id}")
async def update_lead(lead_id: str, body: LeadUpdate, _: dict = Depends(require_admin)):
    update: dict = {}
    if body.status:
        update["$set"] = {"status": body.status}
    if body.note and body.note.strip():
        update["$push"] = {"notes": {"text": body.note.strip(), "at": datetime.now(timezone.utc).isoformat()}}
    if not update:
        raise HTTPException(status_code=400, detail="Nothing to update")
    doc = await db.leads.find_one_and_update({"id": lead_id}, update, projection={"_id": 0},
                                             return_document=ReturnDocument.AFTER)
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return Lead.from_mongo(doc).model_dump()


@api_router.get("/admin/leads/export")
async def export_leads(q: str = "", status: str = "", source: str = "", _: dict = Depends(require_admin)):
    docs = await db.leads.find(_lead_query(q, status, source), {"_id": 0}).sort("created_at", -1).to_list(10000)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Date", "Name", "Company", "Email", "Phone", "Industry", "Product Interest", "Gas Mixture", "Enquiry", "Source", "Status", "Notes"])
    for d in docs:
        notes = " | ".join(n["text"] for n in d.get("notes", []))
        w.writerow([d["created_at"], d["name"], d.get("company", ""), d["email"], d.get("phone", ""), d.get("industry", ""),
                    d.get("product_interest", ""), d.get("gas_mixture", ""), d.get("message", ""), d["source"], d.get("status", ""), notes])
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=manaj-leads.csv"})


# ---------- Quotations ----------
class QuoteItem(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    hsn: str = Field(default="", max_length=20)
    qty: float = Field(gt=0, le=1_000_000)
    unit: str = Field(default="Nos", max_length=20)
    rate: float = Field(ge=0, le=100_000_000)


class QuoteCreate(BaseModel):
    items: List[QuoteItem] = Field(min_length=1, max_length=50)
    gst_percent: float = Field(default=18, ge=0, le=28)
    gst_mode: Literal["CGST+SGST", "IGST"] = "CGST+SGST"
    validity_days: int = Field(default=30, ge=1, le=365)
    payment_terms: str = Field(default="", max_length=500)
    delivery_terms: str = Field(default="", max_length=500)
    reference: str = Field(default="", max_length=200)
    gstin: str = Field(default="", max_length=20)
    notes: str = Field(default="", max_length=2000)


def _fy(d: datetime) -> str:
    start = d.year if d.month >= 4 else d.year - 1
    return f"{start}-{str(start + 1)[-2:]}"


@api_router.post("/admin/leads/{lead_id}/quotes")
async def create_quote(lead_id: str, body: QuoteCreate, _: dict = Depends(require_admin)):
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if not lead:
        raise HTTPException(status_code=404, detail="Not found")
    now = datetime.now(timezone.utc)
    fy = _fy(now)
    seq = (await db.counters.find_one_and_update({"_id": f"quote-{fy}"}, {"$inc": {"seq": 1}}, upsert=True,
                                                 return_document=ReturnDocument.AFTER))["seq"]
    items = [i.model_dump() for i in body.items]
    subtotal = round(sum(i["qty"] * i["rate"] for i in items), 2)
    gst_amount = round(subtotal * body.gst_percent / 100, 2)
    quote = {
        "id": str(uuid.uuid4()), "number": f"MAM/Q/{fy}/{seq:04d}", "lead_id": lead_id,
        "customer": {k: lead.get(k, "") for k in ("name", "company", "email", "phone")},
        "items": items, "subtotal": subtotal, "gst_percent": body.gst_percent, "gst_mode": body.gst_mode,
        "gst_amount": gst_amount, "total": round(subtotal + gst_amount, 2),
        "date": now.strftime("%d-%m-%Y"), "valid_until": (now + timedelta(days=body.validity_days)).strftime("%d-%m-%Y"),
        "validity": f"{body.validity_days} days from the date of quotation",
        **body.model_dump(include={"payment_terms", "delivery_terms", "reference", "gstin", "notes"}),
        "created_at": now.isoformat(),
    }
    await db.quotes.insert_one(dict(quote))
    return quote


@api_router.get("/admin/leads/{lead_id}/quotes")
async def list_quotes(lead_id: str, _: dict = Depends(require_admin)):
    return await db.quotes.find({"lead_id": lead_id}, {"_id": 0}).sort("created_at", -1).to_list(100)


@api_router.get("/admin/quotes/{quote_id}/pdf")
async def quote_pdf(quote_id: str, _: dict = Depends(require_admin)):
    q = await db.quotes.find_one({"id": quote_id}, {"_id": 0})
    if not q:
        raise HTTPException(status_code=404, detail="Not found")
    pdf = await asyncio.to_thread(build_quote_pdf, q)
    fname = q["number"].replace("/", "-") + ".pdf"
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename={fname}"})


app.include_router(api_router)
app.include_router(clerk_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


@app.on_event("startup")
async def start_index_build():
    app.state.index_task = asyncio.create_task(ensure_indexes())


@app.on_event("shutdown")
async def shutdown_db_client():
    app.state.index_task.cancel()
    with suppress(asyncio.CancelledError):
        await app.state.index_task
    client.close()
