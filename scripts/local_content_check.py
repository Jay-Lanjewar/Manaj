"""Exercise content persistence against a disposable loopback MongoDB."""
import asyncio
from uuid import uuid4

from fastapi import HTTPException
from pymongo import AsyncMongoClient

from backend.content import (
    SEED, PublishRequest, RestoreRequest, publish_content, restore_content, save_version,
)


async def main():
    client = AsyncMongoClient(
        "mongodb://127.0.0.1:27028",
        serverSelectionTimeoutMS=3000,
    )
    name = "manaj_phase4_check_" + uuid4().hex
    db = client[name]
    try:
        content = {**SEED, "home": {**SEED["home"], "heading": "Local draft check"}}
        await save_version(db, "draft", "none", {"_id": "draft", "revision": "draft-1", "content": content})
        try:
            await save_version(db, "draft", "none", {"_id": "draft", "revision": "stale", "content": SEED})
            raise AssertionError("Concurrent first save should conflict")
        except HTTPException as exc:
            assert exc.status_code == 409
        published = await publish_content(db, PublishRequest(draft_revision="draft-1", published_revision="none"))
        doc = await db.site_content.find_one({"_id": "published"})
        assert doc["content"]["home"]["heading"] == "Local draft check"
        assert doc["history"][0]["revision"] == "none"
        restored = await restore_content(db, RestoreRequest(revision="none", draft_revision="draft-1"))
        assert (await db.site_content.find_one({"_id": "draft"}))["revision"] == restored
        assert (await db.site_content.find_one({"_id": "published"}))["revision"] == published
        print("Content save conflict, publish, history and restore-to-draft passed.")
    finally:
        try:
            await client.drop_database(name)
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())
