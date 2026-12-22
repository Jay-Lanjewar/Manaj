import asyncio
import os
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
import requests
from fastapi import HTTPException

os.environ.setdefault("MONGO_URL", "mongodb://127.0.0.1:27017")
os.environ.setdefault("DB_NAME", "manaj_auth_tests")

from backend import server


def setup_user_db(monkeypatch, role):
    find_one_and_update = AsyncMock(
        return_value={
            "user_id": "user-test",
            "role": role,
            "env": server.ENV,
        }
    )

    users = SimpleNamespace(
        find_one_and_update=find_one_and_update
    )

    monkeypatch.setattr(
        server, "db", SimpleNamespace(users=users)
    )

    return find_one_and_update


def test_authorized_member_is_promoted_to_admin(monkeypatch):
    db_update = setup_user_db(monkeypatch, "admin")

    monkeypatch.setattr(
        server, "_is_admin_email", lambda uid: True
    )

    result = asyncio.run(
        server.current_member({"user_id": "user-test"})
    )

    assert result["role"] == "admin"

    db_update.assert_awaited_once()
    assert db_update.await_args.args[1]["$set"]["role"] == "admin"


def test_revoked_admin_is_downgraded(monkeypatch):
    db_update = setup_user_db(monkeypatch, "member")

    monkeypatch.setattr(
        server, "_is_admin_email", lambda uid: False
    )

    result = asyncio.run(
        server.current_member({"user_id": "user-test"})
    )

    assert result["role"] == "member"

    db_update.assert_awaited_once()
    assert db_update.await_args.args[1]["$set"]["role"] == "member"


def test_clerk_outage_fails_closed(monkeypatch):
    db_update = setup_user_db(monkeypatch, "member")

    def unavailable(uid):
        raise requests.ConnectionError("Clerk unavailable")

    monkeypatch.setattr(
        server, "_is_admin_email", unavailable
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(
            server.current_member({"user_id": "user-test"})
        )

    assert exc.value.status_code == 503
    db_update.assert_not_awaited()


def test_empty_admin_allowlist_makes_no_clerk_request(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAIL", "")

    def unexpected_request(*args, **kwargs):
        raise AssertionError("Clerk should not be contacted")

    monkeypatch.setattr(server.requests, "get", unexpected_request)

    assert server._is_admin_email("user-test") is False


def test_require_admin_accepts_admin():
    member = {"user_id": "user-test", "role": "admin"}

    result = asyncio.run(server.require_admin(member))

    assert result == member


def test_require_admin_rejects_member():
    member = {"user_id": "user-test", "role": "member"}

    with pytest.raises(HTTPException) as exc:
        asyncio.run(server.require_admin(member))

    assert exc.value.status_code == 403