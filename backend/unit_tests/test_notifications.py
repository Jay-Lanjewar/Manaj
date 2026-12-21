import asyncio
from unittest.mock import Mock
import httpx

from backend import emailer


def test_disabled_email_does_not_deliver(monkeypatch):
    deliver = Mock()
    monkeypatch.setenv("EMAIL_ENABLED", "false")
    monkeypatch.setattr(emailer, "_deliver", deliver)
    assert asyncio.run(emailer.send_email(to=["test@example.com"], subject="Enquiry", html="<p>Test</p>")) == ""
    deliver.assert_not_called()


def test_enabled_email_uses_delivery_adapter(monkeypatch):
    deliver = Mock(return_value="message-id")
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    monkeypatch.setattr(emailer, "_deliver", deliver)
    result = asyncio.run(emailer.send_email(to=["test@example.com"], subject="Enquiry", html="<p>Test</p>"))
    assert result == "message-id"
    deliver.assert_called_once_with(["test@example.com"], "Enquiry", "<p>Test</p>")


def test_resend_retries_use_the_same_key_and_payload(monkeypatch):
    requests = []

    def handle(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "delivery-id"})

    client = httpx.AsyncClient
    monkeypatch.setattr(emailer.httpx, "AsyncClient", lambda **kwargs: client(transport=httpx.MockTransport(handle), **kwargs))
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    monkeypatch.setenv("EMAIL_PROVIDER", "resend")
    monkeypatch.setenv("RESEND_API_KEY", "local-test-placeholder")
    monkeypatch.setenv("EMAIL_FROM", "sender@example.com")
    for _ in range(2):
        assert asyncio.run(emailer.send_email(to=["owner@example.com"], subject="Enquiry",
                                             html="<p>Test</p>", idempotency_key="lead-alert-123")) == "delivery-id"
    assert requests[0].headers["Idempotency-Key"] == requests[1].headers["Idempotency-Key"] == "lead-alert-123"
    assert requests[0].content == requests[1].content
