import asyncio

import pytest
from fastapi import HTTPException, Request

from backend import clerk_auth
from types import SimpleNamespace

def make_request(headers=None):
    headers = headers or {}

    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": "GET",
        "scheme": "https",
        "path": "/api/__clerk/test",
        "raw_path": b"/api/__clerk/test",
        "query_string": b"",
        "headers": [
            (key.lower().encode(), value.encode())
            for key, value in headers.items()
        ],
        "client": ("127.0.0.1", 12345),
        "server": ("localhost", 443),
    }

    async def receive():
        return {
            "type": "http.request",
            "body": b"",
            "more_body": False,
        }

    return Request(scope, receive=receive)


def test_accepts_valid_ipv4_client_ip():
    request = make_request({
        "CF-Connecting-IP": "203.0.113.10",
        "X-Forwarded-For": "198.51.100.20",
    })

    assert clerk_auth._client_ip(request) == "203.0.113.10"


def test_accepts_valid_ipv6_client_ip():
    request = make_request({
        "CF-Connecting-IP": "2001:db8::1",
    })

    assert clerk_auth._client_ip(request) == "2001:db8::1"


def test_rejects_missing_client_ip():
    request = make_request()

    with pytest.raises(HTTPException) as exc:
        clerk_auth._client_ip(request)

    assert exc.value.status_code == 503


def test_rejects_invalid_client_ip():
    request = make_request({
        "CF-Connecting-IP": "not-an-ip",
    })

    with pytest.raises(HTTPException) as exc:
        clerk_auth._client_ip(request)

    assert exc.value.status_code == 503


@pytest.mark.parametrize("proxy_url", [
    "",
    "http://example.com/api/__clerk",
    "https://example.com/wrong-path",
    "https://example.com/api/__clerk?unexpected=1",
    "https://example.com/api/__clerk#fragment",
])
def test_rejects_invalid_proxy_url(monkeypatch, proxy_url):
    monkeypatch.setattr(
        clerk_auth, "_is_production", lambda: True
    )
    monkeypatch.setenv("CLERK_PROXY_URL", proxy_url)

    request = make_request()

    with pytest.raises(HTTPException) as exc:
        asyncio.run(
            clerk_auth.clerk_proxy("test", request)
        )

    assert exc.value.status_code == 503

def test_forwards_valid_proxy_request(monkeypatch):
    monkeypatch.setattr(
        clerk_auth, "_is_production", lambda: True
    )
    monkeypatch.setattr(
        clerk_auth, "_secret_key", lambda: "test-secret"
    )
    monkeypatch.setenv(
        "CLERK_PROXY_URL",
        "https://staging.example.com/api/__clerk",
    )

    calls = {}

    class FakeHeaders:
        def keys(self):
            return ["content-type", "set-cookie"]

        def getlist(self, name):
            values = {
                "content-type": ["application/json"],
                "set-cookie": [
                    "cookie_a=1; Path=/",
                    "cookie_b=2; Path=/",
                ],
            }
            return values.get(name, [])

    class FakeUpstream:
        status_code = 200
        content = b'{"ok": true}'
        raw = SimpleNamespace(headers=FakeHeaders())

    def fake_request(method, url, **kwargs):
        calls["method"] = method
        calls["url"] = url
        calls.update(kwargs)
        return FakeUpstream()

    monkeypatch.setattr(
        clerk_auth._http, "request", fake_request
    )

    request = make_request({
        "CF-Connecting-IP": "203.0.113.10",
        "Authorization": "Bearer test-session",
        "Content-Type": "application/json",
    })

    response = asyncio.run(
        clerk_auth.clerk_proxy("v1/client", request)
    )

    assert response.status_code == 200
    assert response.body == b'{"ok": true}'

    assert calls["url"] == (
        "https://frontend-api.clerk.dev/v1/client"
    )

    headers = calls["headers"]

    assert headers["Clerk-Proxy-Url"] == (
        "https://staging.example.com/api/__clerk"
    )
    assert headers["Clerk-Secret-Key"] == "test-secret"
    assert headers["X-Forwarded-For"] == "203.0.113.10"
    assert headers["authorization"] == "Bearer test-session"

    cookies = [
        value.decode()
        for key, value in response.raw_headers
        if key.lower() == b"set-cookie"
    ]

    assert len(cookies) == 2

def test_failed_post_is_not_retried(monkeypatch):
    monkeypatch.setattr(clerk_auth, "_is_production", lambda: True)
    monkeypatch.setattr(clerk_auth, "_secret_key", lambda: "test-secret")
    monkeypatch.setenv(
        "CLERK_PROXY_URL",
        "https://staging.example.com/api/__clerk",
    )

    calls = {"upstream": 0, "fallback": 0}

    def failed_request(*args, **kwargs):
        calls["upstream"] += 1
        raise clerk_auth.requests.ConnectionError("Connection failed")

    def unexpected_fallback(*args, **kwargs):
        calls["fallback"] += 1
        raise AssertionError("Unsafe fallback retry occurred")

    monkeypatch.setattr(clerk_auth._http, "request", failed_request)
    monkeypatch.setattr(clerk_auth.requests, "request", unexpected_fallback)

    request = make_request({
        "CF-Connecting-IP": "203.0.113.10",
    })
    request.scope["method"] = "POST"

    response = asyncio.run(
        clerk_auth.clerk_proxy("v1/client", request)
    )

    assert response.status_code == 502
    assert calls == {"upstream": 1, "fallback": 0}