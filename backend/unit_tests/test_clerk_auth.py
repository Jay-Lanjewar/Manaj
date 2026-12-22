from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend import clerk_auth


def setup_verification(monkeypatch, claims):
    class FakeJwks:
        def get_signing_key_from_jwt(self, token):
            return SimpleNamespace(key="test-public-key")

    monkeypatch.setattr(
        clerk_auth, "_secret_key", lambda: "test-secret"
    )
    monkeypatch.setattr(
        clerk_auth, "_jwks_client", lambda secret: FakeJwks()
    )
    monkeypatch.setattr(
        clerk_auth.jwt,
        "decode",
        lambda token, **kwargs: claims,
    )


def test_allowed_authorized_party(monkeypatch):
    claims = {
        "sub": "user_test",
        "azp": "https://staging.example.com",
    }
    setup_verification(monkeypatch, claims)
    monkeypatch.setenv(
        "CLERK_AUTHORIZED_PARTIES",
        "https://staging.example.com",
    )

    assert clerk_auth.verify_session_token("test-token") == claims


def test_rejects_unauthorized_party(monkeypatch):
    claims = {
        "sub": "user_test",
        "azp": "https://unknown.example.com",
    }
    setup_verification(monkeypatch, claims)
    monkeypatch.setenv(
        "CLERK_AUTHORIZED_PARTIES",
        "https://staging.example.com",
    )

    with pytest.raises(HTTPException) as exc:
        clerk_auth.verify_session_token("test-token")

    assert exc.value.status_code == 401


def test_allows_missing_azp_claim(monkeypatch):
    claims = {"sub": "user_test"}
    setup_verification(monkeypatch, claims)
    monkeypatch.delenv("CLERK_AUTHORIZED_PARTIES", raising=False)

    assert clerk_auth.verify_session_token("test-token") == claims


def test_rejects_missing_allowlist_when_azp_exists(monkeypatch):
    claims = {
        "sub": "user_test",
        "azp": "https://staging.example.com",
    }
    setup_verification(monkeypatch, claims)
    monkeypatch.delenv("CLERK_AUTHORIZED_PARTIES", raising=False)

    with pytest.raises(HTTPException) as exc:
        clerk_auth.verify_session_token("test-token")

    assert exc.value.status_code == 503


def test_rejects_wildcard_allowlist(monkeypatch):
    claims = {
        "sub": "user_test",
        "azp": "https://staging.example.com",
    }
    setup_verification(monkeypatch, claims)
    monkeypatch.setenv(
        "CLERK_AUTHORIZED_PARTIES",
        "https://*.example.com",
    )

    with pytest.raises(HTTPException) as exc:
        clerk_auth.verify_session_token("test-token")

    assert exc.value.status_code == 503