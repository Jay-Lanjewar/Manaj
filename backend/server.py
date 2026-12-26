import asyncio
import csv
import io
import os
import re
import time
import uuid
import logging
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import List, Literal, Optional

import requests
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr, Field, field_validator
from pymongo import (
    ASCENDING,
    DESCENDING,
    AsyncMongoClient,
    IndexModel,
    ReturnDocument,
)
from pymongo.errors import DuplicateKeyError, PyMongoError
from starlette.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(level=logging.INFO)

logging.info(
    "Clerk environment check: publishable_key_present=%s, secret_key_present=%s",
    bool(os.environ.get("CLERK_PUBLISHABLE_KEY")),
    bool(os.environ.get("CLERK_SECRET_KEY")),
)

try:  # launched as `backend.server` (the default)
    from backend.clerk_auth import clerk_router, require_user
    from backend.notifier import notify_whatsapp
    from backend.quote_pdf import build_quote_pdf
    from backend.quote_math import calculate_totals
    from backend.lead_security import (
        verify_turnstile,
    )
except ModuleNotFoundError:  # launched from inside backend/ as `server`
    from clerk_auth import clerk_router, require_user
    from notifier import notify_whatsapp
    from quote_pdf import build_quote_pdf
    from quote_math import calculate_totals
    from lead_security import (
        verify_turnstile,
    )

from fastapi.responses import Response

class DatabaseProxy:
    """Provides the active database to routers created before application startup."""

    def __init__(self):
        self._database = None

    def bind(self, database):
        if self._database is not None:
            raise RuntimeError("MongoDB database is already bound")
        self._database = database

    def unbind(self, database):
        if self._database is database:
            self._database = None

    def _get_database(self):
        if self._database is None:
            raise RuntimeError(
                "MongoDB database is unavailable outside application lifespan"
            )
        return self._database

    def __getattr__(self, name):
        return getattr(self._get_database(), name)

    def __getitem__(self, name):
        return self._get_database()[name]


db = DatabaseProxy()

INDEXES: dict[str, list[IndexModel]] = {
    "leads": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("created_at", DESCENDING)], name="created_desc"),
        IndexModel([("status", ASCENDING)], name="status"),
        IndexModel([("source", ASCENDING)], name="source"),
        IndexModel([("notification.state", ASCENDING), ("notification.next_at", ASCENDING)], name="notification_due"),
    ],
    "quotes": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("lead_id", ASCENDING), ("created_at", DESCENDING)], name="lead_created"),
    ],
    "users": [IndexModel([("user_id", ASCENDING)], name="user_id", unique=True)],
    "media": [IndexModel([("created_at", DESCENDING)], name="created_desc")],
}
_bg_tasks: set = set()


async def ensure_indexes() -> bool:
    ready = True
    for collection, models in INDEXES.items():
        for model in models:
            try:
                await db[collection].create_indexes([model])
            except Exception as exc:
                ready = False
                logging.getLogger(__name__).error("ensure_indexes(%s.%s): %s", collection, model.document["name"], exc)
    return ready


@asynccontextmanager
async def lifespan(app: FastAPI):
    mongo_client = None
    database = None
    bound = False

    index_task = None
    notification_task = None

    app.state.indexes_ready = False

    async def prepare_indexes():
        while not await ensure_indexes():
            await asyncio.sleep(10)
        app.state.indexes_ready = True

    try:
        mongo_client = AsyncMongoClient(
            os.environ["MONGO_URL"],
            maxPoolSize=30,
            minPoolSize=0,
            serverSelectionTimeoutMS=3000,
            connectTimeoutMS=3000,
            socketTimeoutMS=8000,
            waitQueueTimeoutMS=3000,
        )

        database = mongo_client[os.environ["DB_NAME"]]

        db.bind(database)
        bound = True

        await mongo_client.admin.command("ping")

        index_task = asyncio.create_task(prepare_indexes())
        app.state.index_task = index_task

        notification_task = asyncio.create_task(
            notification_worker(db)
        )
        app.state.notification_task = notification_task

        yield

    finally:
        tasks = [
            task
            for task in (index_task, notification_task)
            if task is not None
        ]

        for task in tasks:
            task.cancel()

        try:
            if tasks:
                await asyncio.gather(
                    *tasks,
                    return_exceptions=True,
                )
        finally:
            try:
                if bound:
                    db.unbind(database)
            finally:
                if mongo_client is not None:
                    await mongo_client.close()


app = FastAPI(lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ---------- Roles (Clerk) ----------
ROLES = ["admin", "member"]
DEFAULT_ROLE = "member"
ENV = "live" if os.environ.get("CLERK_PUBLISHABLE_KEY", "").startswith("pk_live_") else "preview"


def effective_role(role) -> str:
    return role if role in ROLES else DEFAULT_ROLE


def _is_admin_email(user_id: str) -> bool:
    admins = {
        e.strip().lower()
        for e in os.environ.get("ADMIN_EMAIL", "").split(",")
        if e.strip()
    }

    if not admins:
        return False

    r = requests.get(
        f"https://api.clerk.com/v1/users/{user_id}",
        timeout=10,
        headers={
            "Authorization": f"Bearer {os.environ['CLERK_SECRET_KEY']}",
            "User-Agent": "emergent-app",
        },
    )
    r.raise_for_status()

    return any(
        e["email_address"].lower() in admins
        and (e.get("verification") or {}).get("status") == "verified"
        for e in r.json()["email_addresses"]
    )



async def current_member(user: dict = Depends(require_user)) -> dict:
    uid = user["user_id"]

    try:
        is_admin = await asyncio.to_thread(_is_admin_email, uid)
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logging.getLogger(__name__).warning(
            "Admin authorization unavailable: %s", type(exc).__name__
        )
        raise HTTPException(
            status_code=503,
            detail="Admin authorization temporarily unavailable",
        )

    role = "admin" if is_admin else DEFAULT_ROLE

    try:
        member = await db.users.find_one_and_update(
            {"user_id": uid},
            {"$set": {"role": role, "env": ENV}},
            upsert=True,
            projection={"_id": 0},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError:
        member = await db.users.find_one_and_update(
            {"user_id": uid},
            {"$set": {"role": role, "env": ENV}},
            projection={"_id": 0},
            return_document=ReturnDocument.AFTER,
        )

    if not member:
        raise HTTPException(
            status_code=503,
            detail="Unable to load user authorization",
        )

    return {
        **member,
        "env": ENV,
        "role": effective_role(member["role"]),
    }


async def require_admin(member: dict = Depends(current_member)) -> dict:
    if member["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")

    return member


# ---------- Models ----------
STATUSES = ["New", "Contacted", "Converted", "Closed"]
PHONE_RE = re.compile(r"^[0-9+()\-\s]{7,20}$")

PLACEHOLDER_EMAIL_DOMAINS = {
    "example.com",
    "example.org",
    "example.net",
    "test.com",
    "invalid",
    "localhost",
}

RESERVED_EMAIL_SUFFIXES = (
    ".example",
    ".invalid",
    ".test",
    ".localhost",
    ".local",
)

class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    company: str = Field(default="", max_length=150)
    email: EmailStr
    phone: str = Field(default="", max_length=20)
    industry: str = Field(default="", max_length=100)
    product_interest: str = Field(default="", max_length=150)
    message: str = Field(min_length=15, max_length=3000)
    gas_mixture: str = Field(default="", max_length=2000)
    source: Literal["Website", "Chatbot"] = "Website"
    website: str = ""  # honeypot
    turnstile_token: str = Field(default="", max_length=2048)

    @field_validator("name", "company", "industry", "product_interest", "message", "phone", "gas_mixture")
    @classmethod
    def strip(cls, v: str) -> str:
        return v.strip()

    @field_validator("email")
    @classmethod
    def reject_placeholder_email(cls, value: EmailStr) -> str:
        address = str(value).strip().lower()
        domain = address.rsplit("@", 1)[-1]

        reserved = (
            domain in PLACEHOLDER_EMAIL_DOMAINS
            or any(domain.endswith(suffix) for suffix in RESERVED_EMAIL_SUFFIXES)
        )

        if reserved:
            raise ValueError(
                "Please enter an email address that can receive messages."
            )

        return address

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        if v and not PHONE_RE.match(v):
            raise ValueError("Invalid phone number")
        return v
    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name must contain at least 2 characters")
        return value


    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 15:
            raise ValueError("Please provide at least 15 characters of enquiry details")
        return value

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
    # Silently discard submissions caught by the honeypot.
    if body.website:
        return {"ok": True}

    ip = (
        request.headers.get("x-forwarded-for")
        or (request.client.host if request.client else "")
    ).split(",")[-1].strip()

    if _rate_limited(ip):
        raise HTTPException(
            status_code=429,
            detail="Too many enquiries. Please try again later.",
        )

    # Enforce Turnstile only when explicitly configured as required.
    await verify_turnstile(body.turnstile_token)

    lead = Lead(
        id=str(uuid.uuid4()),
        created_at=datetime.now(timezone.utc).isoformat(),
        **body.model_dump(
            exclude={"website", "turnstile_token"}
        ),
    )

    record = {
        **lead.model_dump(),
        "notification": notification_record(lead.email),
    }

    await db.leads.insert_one(record)

    # Notify the owner asynchronously. Notification failures
    # must never prevent an enquiry from being saved.
    task = asyncio.create_task(
        notify_whatsapp(lead.model_dump())
    )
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

@api_router.get("/admin/leads/{lead_id}")
async def get_lead(lead_id: str, _: dict = Depends(require_admin)):
    doc = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if not doc:
        raise HTTPException(404, "Not found")
    return Lead.from_mongo(doc).model_dump()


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
    subtotal, gst_amount, total = calculate_totals(items, body.gst_percent)
    quote = {
        "id": str(uuid.uuid4()), "number": f"MAM/Q/{fy}/{seq:04d}", "lead_id": lead_id,
        "customer": {k: lead.get(k, "") for k in ("name", "company", "email", "phone")},
        "items": items, "subtotal": subtotal, "gst_percent": body.gst_percent, "gst_mode": body.gst_mode,
        "gst_amount": gst_amount, "total": total,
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
from backend.content import make_content_router
from backend.operations import make_operations_router, notification_record, notification_worker
app.include_router(make_content_router(db, require_admin), prefix="/api")
app.include_router(make_operations_router(db, require_admin, app), prefix="/api")


@app.exception_handler(PyMongoError)
async def database_error(request: Request, exc: PyMongoError):
    logging.getLogger(__name__).error("Database operation failed: %s", type(exc).__name__)
    return Response(content='{"detail":"Database temporarily unavailable"}', status_code=503, media_type="application/json")

cors_origins = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

if "*" in cors_origins:
    raise RuntimeError(
        "CORS_ORIGINS must contain explicit origins, not a wildcard."
    )

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')