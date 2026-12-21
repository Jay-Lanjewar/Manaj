"""Owner email and optional WhatsApp alerts."""
import json
import logging
import os
from html import escape

import httpx

try:
    from backend.emailer import EMAIL_FROM_NAME, send_email
except ModuleNotFoundError:
    from emailer import EMAIL_FROM_NAME, send_email

logger = logging.getLogger(__name__)
OWNER_EMAIL = os.environ.get("OWNER_EMAIL") or "manish@manaj.in"
OWNER_WHATSAPP = "whatsapp:+917977154291"
TEST_DOMAINS = {"example.com", "example.org", "example.net", "test.com"}  # automated test leads never alert the owner
FIELDS = [("Name", "name"), ("Company", "company"), ("Email", "email"), ("Phone", "phone"), ("Industry", "industry"),
          ("Product interest", "product_interest"), ("Gas mixture", "gas_mixture"), ("Enquiry", "message"), ("Source", "source")]


def _one_line(s: str, n: int) -> str:
    return " ".join(str(s).split())[:n]


def _email_html(lead: dict) -> str:
    site = os.environ.get("PUBLIC_SITE_URL", "").rstrip("/")
    link = f'{site}/admin?lead={lead["id"]}' if site else ""
    portal = (f'<a href="{escape(link, quote=True)}">Open this enquiry in the company portal</a>'
              if link else "Open the Owner Dashboard on your website to view this enquiry.")
    rows = "".join(
        f'<tr><td style="padding:8px 12px;border-bottom:1px solid #e5e7eb;color:#64748b;font-size:12px;width:140px;vertical-align:top">{label}</td>'
        f'<td style="padding:8px 12px;border-bottom:1px solid #e5e7eb;font-size:14px;color:#0b1220;white-space:pre-wrap">{escape(str(lead.get(key) or "-"))}</td></tr>'
        for label, key in FIELDS)
    return (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f8fa;padding:24px 0">'
        '<tr><td align="center"><table role="presentation" width="600" cellpadding="0" cellspacing="0" style="background:#ffffff;font-family:Arial,sans-serif">'
        '<tr><td style="background:#12408e;color:#ffffff;padding:20px 24px;font-size:20px;font-weight:bold">New enquiry received</td></tr>'
        '<tr><td style="padding:8px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">'
        f'{rows}</table></td></tr>'
        f'<tr><td style="padding:16px 24px;font-size:12px;color:#64748b">{portal}</td></tr>'
        f'<tr><td style="padding:16px 24px;border-top:3px solid #5cb247;font-size:11px;color:#94a3b8">Sent by {escape(EMAIL_FROM_NAME)} website. CERGAZ is a brand of Manaj Advanced Materials LLP.</td></tr>'
        '</table></td></tr></table>')


async def _send_email_alert(lead: dict) -> None:
    if not os.environ.get("PUBLIC_SITE_URL"):
        raise RuntimeError("PUBLIC_SITE_URL is required for enquiry alerts")
    subject = f"New {lead['source']} enquiry: {_one_line(lead['name'], 60)}" + (f" ({_one_line(lead['company'], 60)})" if lead.get("company") else "")
    await send_email(to=[OWNER_EMAIL], subject=subject, html=_email_html(lead), idempotency_key=f"lead-alert-{lead['id']}")


async def _send_whatsapp_alert(lead: dict) -> None:
    sid, token, sender = (os.environ.get(k) for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_WHATSAPP_FROM"))
    if not (sid and token and sender):
        return
    sender = sender if sender.startswith("whatsapp:") else f"whatsapp:{sender}"
    form = {"From": sender, "To": OWNER_WHATSAPP}
    content_sid = os.environ.get("TWILIO_CONTENT_SID")
    if content_sid:  # approved template: {{1}} name, {{2}} company/email, {{3}} product
        form["ContentSid"] = content_sid
        form["ContentVariables"] = json.dumps({"1": _one_line(lead["name"], 100),
                                               "2": _one_line(lead.get("company") or lead["email"], 100),
                                               "3": _one_line(lead.get("product_interest") or "General enquiry", 150)})
    else:
        form["Body"] = (f"New {lead['source']} enquiry - Manaj website\n"
                        f"Name: {_one_line(lead['name'], 100)}\nCompany: {_one_line(lead.get('company') or '-', 100)}\n"
                        f"Email: {lead['email']}\nPhone: {lead.get('phone') or '-'}\n"
                        f"Product: {_one_line(lead.get('product_interest') or '-', 150)}\n"
                        f"Mixture: {_one_line(lead.get('gas_mixture') or '-', 300)}\n"
                        f"Details: {_one_line(lead.get('message') or '-', 600)}")
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json", data=form, auth=(sid, token))
    if r.is_error:
        code = (r.json() if r.headers.get("content-type", "").startswith("application/json") else {}).get("code")
        logger.warning("WhatsApp alert failed: HTTP %s, Twilio code %s", r.status_code, code)


async def notify_whatsapp(lead: dict) -> None:
    if lead["email"].lower().rsplit("@", 1)[-1] in TEST_DOMAINS:
        return
    for fn in (_send_whatsapp_alert,):
        try:
            await fn(lead)
        except Exception as exc:  # alerts must never affect lead capture
            logger.warning("%s failed for lead %s: %s", fn.__name__, lead["id"], getattr(exc, "detail", exc))
