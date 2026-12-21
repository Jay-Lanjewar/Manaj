"""Database readiness and persistent enquiry email delivery."""
import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from pymongo import ReturnDocument

from backend.notifier import TEST_DOMAINS, _send_email_alert

logger = logging.getLogger(__name__)
MAX_ATTEMPTS = 5


def notification_record(email: str) -> dict:
    enabled = os.environ.get("EMAIL_ENABLED", "false").lower() == "true"
    skipped = email.lower().rsplit("@", 1)[-1] in TEST_DOMAINS
    state = "skipped" if skipped else "pending" if enabled else "disabled"
    return {"state": state, "attempts": 0, "next_at": datetime.now(timezone.utc)}


async def deliver_one(db) -> bool:
    now = datetime.now(timezone.utc)
    doc = await db.leads.find_one_and_update(
        {"$or": [
            {"notification.state": {"$in": ["pending", "retry"]}, "notification.next_at": {"$lte": now}},
            {"notification.state": "processing", "notification.lease_until": {"$lte": now}},
        ]},
        {"$set": {"notification.state": "processing", "notification.lease_until": now + timedelta(seconds=90)},
         "$inc": {"notification.attempts": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if not doc:
        return False
    attempt = doc["notification"]["attempts"]
    try:
        if os.environ.get("EMAIL_ENABLED", "false").lower() != "true":
            state = "disabled"
        else:
            await _send_email_alert(doc)
            state = "sent"
        update = {"notification.state": state, "notification.updated_at": now}
    except Exception as exc:
        state = "failed" if attempt >= MAX_ATTEMPTS else "retry"
        logger.warning("Enquiry email %s attempt %s: %s", doc["id"], attempt, type(exc).__name__)
        update = {"notification.state": state, "notification.last_error": type(exc).__name__,
                  "notification.next_at": now + timedelta(seconds=min(30 * 2 ** attempt, 3600))}
    await db.leads.update_one({"id": doc["id"]}, {"$set": update, "$unset": {"notification.lease_until": ""}})
    return True


async def notification_worker(db):
    while True:
        try:
            worked = await deliver_one(db)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Notification worker could not access the database")
            worked = False
        if not worked:
            await asyncio.sleep(5)


def make_operations_router(db, admin_dependency, app):
    router = APIRouter()

    @router.get("/health/live")
    async def live():
        return {"status": "live"}

    @router.get("/health/ready")
    async def ready(response: Response):
        try:
            await asyncio.wait_for(db.command("ping"), timeout=3)
            if not getattr(app.state, "indexes_ready", False):
                raise RuntimeError("Indexes not ready")
        except Exception:
            response.status_code = 503
            return {"status": "not_ready"}
        return {"status": "ready"}

    @router.get("/admin/notifications")
    async def notifications(_=Depends(admin_dependency)):
        docs = await db.leads.find(
            {"notification.state": {"$in": ["retry", "failed", "pending", "processing"]}},
            {"_id": 0, "id": 1, "name": 1, "notification": 1},
        ).sort("created_at", -1).to_list(200)
        return docs

    @router.post("/admin/notifications/{lead_id}/retry")
    async def retry_notification(lead_id: str, _=Depends(admin_dependency)):
        result = await db.leads.update_one(
            {"id": lead_id, "notification.state": {"$in": ["failed", "retry", "disabled"]}},
            {"$set": {"notification.state": "pending", "notification.attempts": 0,
                      "notification.next_at": datetime.now(timezone.utc)},
             "$unset": {"notification.last_error": "", "notification.lease_until": ""}},
        )
        if not result.matched_count:
            raise HTTPException(404, "No retryable notification found")
        return {"ok": True}

    return router
