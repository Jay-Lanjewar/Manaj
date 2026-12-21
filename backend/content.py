"""Structured website drafts, publishing and media metadata."""
import asyncio
import io
import json
import logging
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import boto3
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field, model_validator
from pymongo.errors import DuplicateKeyError

logger = logging.getLogger(__name__)
SEED = json.loads((Path(__file__).parent / "site_seed.json").read_text(encoding="utf-8"))
MAX_MEDIA_BYTES = 20 * 1024 * 1024


class HomeContent(BaseModel):
    heading: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=1200)
    promotionHeading: str = Field(min_length=1, max_length=160)
    promotionDescription: str = Field(min_length=1, max_length=1200)
    actionLabel: str = Field(min_length=1, max_length=80)


class CompanyContent(BaseModel):
    heading: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=3000)
    approach: str = Field(min_length=1, max_length=3000)
    mission: str = Field(min_length=1, max_length=1500)
    vision: str = Field(min_length=1, max_length=1500)


class ContactContent(BaseModel):
    email: str = Field(max_length=254)
    salesEmail: str = Field(max_length=254)
    website: str = Field(max_length=254)
    phone: str = Field(max_length=80)
    phoneHref: str = Field(max_length=100)
    whatsapp: str = Field(max_length=30)
    address: str = Field(max_length=500)


class Branding(BaseModel):
    manajLogo: str = Field(max_length=1000)
    cergazLogo: str = Field(max_length=1000)
    brochure: str = Field(max_length=1000)


class SpecificationTable(BaseModel):
    head: list[str] = Field(min_length=1, max_length=20)
    rows: list[list[str]] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def consistent_columns(self):
        if any(len(row) != len(self.head) for row in self.rows):
            raise ValueError("Table rows must match the column headings")
        return self


class Product(BaseModel):
    slug: str = Field(min_length=1, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=100)
    summary: str = Field(max_length=3000)
    image: str = Field(default="", max_length=1000)
    image2: str = Field(default="", max_length=1000)
    features: list[str] = Field(default_factory=list, max_length=30)
    specs: list[list[str]] = Field(default_factory=list, max_length=50)
    table: Optional[SpecificationTable] = None
    note: Optional[str] = None
    visible: bool = True
    archived: bool = False
    order: int = 0


class SiteContent(BaseModel):
    home: HomeContent
    company: CompanyContent
    contact: ContactContent
    branding: Branding
    products: list[Product] = Field(max_length=200)


class DraftUpdate(BaseModel):
    content: SiteContent
    revision: str


class PublishRequest(BaseModel):
    draft_revision: str
    published_revision: str


class RestoreRequest(BaseModel):
    revision: str
    draft_revision: str


def revision_of(document):
    return document.get("revision", "legacy") if document else "none"


def revision_filter(key, revision):
    if revision == "legacy":
        return {"_id": key, "revision": {"$exists": False}}
    return {"_id": key, "revision": revision}


async def save_version(db, key, previous, document):
    if previous == "none":
        try:
            await db.site_content.insert_one(document)
            return
        except DuplicateKeyError:
            pass
    else:
        result = await db.site_content.replace_one(revision_filter(key, previous), document)
        if result.matched_count:
            return
    raise HTTPException(409, "Content changed elsewhere. Reload before saving.")


async def publish_content(db, body):
    draft_doc = await db.site_content.find_one({"_id": "draft"})
    if not draft_doc:
        raise HTTPException(400, "Save a draft before publishing")
    if revision_of(draft_doc) != body.draft_revision:
        raise HTTPException(409, "Draft changed elsewhere. Reload before publishing.")
    previous = await db.site_content.find_one({"_id": "published"})
    if revision_of(previous) != body.published_revision:
        raise HTTPException(409, "Published content changed. Reload before publishing.")
    now = datetime.now(timezone.utc)
    snapshot = {"revision": revision_of(previous), "content": previous["content"] if previous else SEED,
                "published_at": previous.get("published_at") if previous else None}
    history = ([snapshot] + (previous or {}).get("history", []))[:5]
    revision = str(uuid.uuid4())
    await save_version(db, "published", body.published_revision,
                       {"_id": "published", "revision": revision, "content": draft_doc["content"],
                        "published_at": now, "history": history})
    return revision


async def restore_content(db, body):
    doc = await db.site_content.find_one({"_id": "published"})
    snapshot = next((item for item in (doc or {}).get("history", [])
                     if item["revision"] == body.revision), None)
    if not snapshot:
        raise HTTPException(404, "Revision not found")
    revision = str(uuid.uuid4())
    await save_version(db, "draft", body.draft_revision,
                       {"_id": "draft", "revision": revision, "content": snapshot["content"]})
    return revision


def make_content_router(db, admin_dependency):
    router = APIRouter()

    async def read_version(version):
        doc = await db.site_content.find_one({"_id": version})
        return doc["content"] if doc else SEED

    @router.get("/content/public")
    async def published(response: Response):
        content = dict(await read_version("published"))
        content["products"] = sorted((p for p in content["products"] if p["visible"] and not p.get("archived", False)), key=lambda p: p["order"])
        response.headers["Cache-Control"] = "public, max-age=60"
        return content

    @router.get("/admin/content/draft")
    async def draft(_=Depends(admin_dependency)):
        doc = await db.site_content.find_one({"_id": "draft"})
        published_doc = await db.site_content.find_one({"_id": "published"})
        return {"content": doc["content"] if doc else published_doc["content"] if published_doc else SEED,
                "revision": revision_of(doc), "published_revision": revision_of(published_doc)}

    @router.put("/admin/content/draft")
    async def save_draft(body: DraftUpdate, _=Depends(admin_dependency)):
        slugs = [p.slug for p in body.content.products]
        if len(slugs) != len(set(slugs)):
            raise HTTPException(422, "Product slugs must be unique")
        revision = str(uuid.uuid4())
        await save_version(db, "draft", body.revision,
                           {"_id": "draft", "revision": revision, "content": body.content.model_dump()})
        return {"revision": revision}

    @router.post("/admin/content/publish")
    async def publish(body: PublishRequest, _=Depends(admin_dependency)):
        return {"revision": await publish_content(db, body)}

    @router.get("/admin/content/history")
    async def history(_=Depends(admin_dependency)):
        doc = await db.site_content.find_one({"_id": "published"})
        return [{k: entry.get(k) for k in ("revision", "published_at")}
                for entry in (doc or {}).get("history", [])]

    @router.post("/admin/content/restore")
    async def restore(body: RestoreRequest, _=Depends(admin_dependency)):
        return {"revision": await restore_content(db, body)}

    @router.get("/admin/media")
    async def media(_=Depends(admin_dependency)):
        bundled = [
            {"id": path, "name": path.rsplit("/", 1)[-1], "url": path, "kind": "pdf" if path.endswith(".pdf") else "image"}
            for path in sorted({
                *SEED["branding"].values(),
                *(p[k] for p in SEED["products"] for k in ("image", "image2") if p.get(k)),
            })
        ]
        uploaded = await db.media.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
        return uploaded + bundled

    @router.post("/admin/media")
    async def upload(file: UploadFile = File(...), _=Depends(admin_dependency)):
        data = await file.read(MAX_MEDIA_BYTES + 1)
        if not data or len(data) > MAX_MEDIA_BYTES:
            raise HTTPException(413, "Choose a file up to 20 MB")
        if data.startswith(b"%PDF-"):
            extension, mime, kind = "pdf", "application/pdf", "pdf"
        else:
            try:
                with Image.open(io.BytesIO(data)) as image:
                    fmt = image.format
                    image.verify()
                extension, mime = {"JPEG": ("jpg", "image/jpeg"), "PNG": ("png", "image/png"), "WEBP": ("webp", "image/webp")}[fmt]
                kind = "image"
            except (UnidentifiedImageError, OSError, KeyError, ValueError):
                raise HTTPException(422, "Choose a JPEG, PNG, WebP or PDF file")
        names = ("R2_ENDPOINT_URL", "R2_BUCKET", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_PUBLIC_URL")
        if not all(os.environ.get(n) for n in names):
            raise HTTPException(503, "Media storage is not configured")
        key = f"media/{uuid.uuid4()}.{extension}"

        def store():
            storage = boto3.client("s3", endpoint_url=os.environ["R2_ENDPOINT_URL"], region_name="auto",
                                   aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                                   aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"])
            storage.put_object(Bucket=os.environ["R2_BUCKET"], Key=key, Body=data, ContentType=mime)

        try:
            await asyncio.to_thread(store)
        except Exception:
            logger.exception("Media storage failed")
            raise HTTPException(502, "Media storage is unavailable")
        record = {"id": key, "name": Path(file.filename or key).name,
                  "url": os.environ["R2_PUBLIC_URL"].rstrip("/") + "/" + key,
                  "kind": kind, "size": len(data), "created_at": datetime.now(timezone.utc).isoformat()}
        await db.media.insert_one(dict(record))
        return record

    return router
