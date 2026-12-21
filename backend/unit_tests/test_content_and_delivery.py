import asyncio
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from backend.content import SEED, SiteContent
from backend import operations


def test_existing_content_can_be_saved():
    content = SiteContent.model_validate(SEED)
    assert len(content.products) == len(SEED["products"])
    assert content.branding.brochure == "/cergaz-brochure.pdf"


def test_specification_table_requires_matching_columns():
    content = deepcopy(SEED)
    content["products"][0]["table"] = {"head": ["A", "B"], "rows": [["one"]]}
    with pytest.raises(ValidationError):
        SiteContent.model_validate(content)


def test_email_failure_is_retried(monkeypatch):
    collection = SimpleNamespace(
        find_one_and_update=AsyncMock(return_value={"id": "local-test", "notification": {"attempts": 1}}),
        update_one=AsyncMock(),
    )
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    monkeypatch.setattr(operations, "_send_email_alert", AsyncMock(side_effect=RuntimeError("offline")))
    assert asyncio.run(operations.deliver_one(SimpleNamespace(leads=collection)))
    update = collection.update_one.await_args.args[1]["$set"]
    assert update["notification.state"] == "retry"
    assert "notification.next_at" in update


def test_email_stops_after_final_attempt(monkeypatch):
    collection = SimpleNamespace(
        find_one_and_update=AsyncMock(return_value={"id": "local-test", "notification": {"attempts": 5}}),
        update_one=AsyncMock(),
    )
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    monkeypatch.setattr(operations, "_send_email_alert", AsyncMock(side_effect=RuntimeError("offline")))
    asyncio.run(operations.deliver_one(SimpleNamespace(leads=collection)))
    assert collection.update_one.await_args.args[1]["$set"]["notification.state"] == "failed"
