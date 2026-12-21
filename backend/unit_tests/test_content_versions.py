import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from backend.content import revision_filter, revision_of, save_version


def test_legacy_and_missing_revisions():
    assert revision_of(None) == "none"
    assert revision_of({"content": {}}) == "legacy"
    assert revision_filter("draft", "legacy") == {"_id": "draft", "revision": {"$exists": False}}


def test_stale_draft_cannot_overwrite():
    collection = SimpleNamespace(replace_one=AsyncMock(return_value=SimpleNamespace(matched_count=0)))
    with pytest.raises(HTTPException) as error:
        asyncio.run(save_version(SimpleNamespace(site_content=collection), "draft", "old", {"_id": "draft"}))
    assert error.value.status_code == 409
    assert collection.replace_one.await_args.args[0] == {"_id": "draft", "revision": "old"}


def test_simultaneous_first_draft_is_rejected():
    collection = SimpleNamespace(insert_one=AsyncMock(side_effect=DuplicateKeyError("exists")))
    with pytest.raises(HTTPException) as error:
        asyncio.run(save_version(SimpleNamespace(site_content=collection), "draft", "none", {"_id": "draft"}))
    assert error.value.status_code == 409
