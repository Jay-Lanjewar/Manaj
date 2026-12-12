# Iteration 3: admin quotations API (create/list/pdf, numbering, GST maths, RBAC, validation) + lead save unaffected by background alerts.
import re
import subprocess
import time
import uuid

import pytest
import requests
from test_leads_api import API, H, post_lead, _lead, CREATED as LEAD_IDS  # noqa: F401
from clerk_helpers import mongo

QUOTE_IDS = []


@pytest.fixture(scope="module", autouse=True)
def cleanup_quotes():
    yield
    if QUOTE_IDS:
        mongo().quotes.delete_many({"id": {"$in": list(QUOTE_IDS)}})


@pytest.fixture(scope="module")
def lead_id():
    r = post_lead(_lead(product_interest="Calibration Gas Standards", gas_mixture="Components: H2S: 25 ppm | Balance: N2 (Nitrogen)"))
    assert r.status_code == 200, r.text
    return r.json()["id"]


BODY = {"items": [{"description": "TEST_H2S 25 ppm in N2, 58L", "hsn": "2804", "qty": 5, "unit": "Nos", "rate": 4500.5},
                  {"description": "TEST_Regulator", "hsn": "8481", "qty": 2, "unit": "Nos", "rate": 1250}],
        "gst_percent": 18, "gst_mode": "CGST+SGST", "validity_days": 15, "payment_terms": "100% advance",
        "delivery_terms": "Ex-works Pune", "reference": "TEST_ref", "gstin": "27ABCDE1234F1Z5", "notes": "TEST_note"}


def mk(tokens, lead, body=BODY, who="admin"):
    r = requests.post(f"{API}/admin/leads/{lead}/quotes", json=body, headers=H(tokens[who]) if who else {}, timeout=20)
    if r.status_code == 200:
        QUOTE_IDS.append(r.json()["id"])
    return r


class TestAlertsNonBlocking:
    def test_lead_fast_and_logged(self, lead_id):
        t = time.time()
        r = post_lead(_lead(name="TEST_Alert " + uuid.uuid4().hex[:4]))
        assert r.status_code == 200 and time.time() - t < 5
        assert mongo().leads.find_one({"id": r.json()["id"]}) is not None
        time.sleep(4)
        log = subprocess.run("tail -n 300 /var/log/supervisor/backend.err.log", shell=True, capture_output=True, text=True).stdout
        print("email log lines:", [ln for ln in log.splitlines() if "Email" in ln or "email" in ln][-3:])
        assert "Email paused" in log or "_send_email_alert" in log or "email" in log.lower()


class TestQuotes:
    def test_rbac(self, tokens, lead_id):
        assert mk(tokens, lead_id, who=None).status_code == 401
        assert mk(tokens, lead_id, who="member").status_code == 403
        assert requests.get(f"{API}/admin/leads/{lead_id}/quotes", headers=H(tokens["member"]), timeout=10).status_code == 403
        assert requests.get(f"{API}/admin/quotes/x/pdf", timeout=10).status_code == 401

    def test_create_sequential_totals_list_pdf(self, tokens, lead_id):
        r1, r2 = mk(tokens, lead_id), mk(tokens, lead_id, {**BODY, "gst_mode": "IGST", "gst_percent": 12})
        assert r1.status_code == 200 and r2.status_code == 200, r1.text
        q1, q2 = r1.json(), r2.json()
        assert re.fullmatch(r"MAM/Q/\d{4}-\d{2}/\d{4}", q1["number"])
        assert int(q2["number"][-4:]) == int(q1["number"][-4:]) + 1
        assert q1["subtotal"] == round(5 * 4500.5 + 2 * 1250, 2) == 25002.5
        assert q1["gst_amount"] == round(25002.5 * 0.18, 2) and q1["total"] == round(25002.5 * 1.18, 2)
        assert q2["gst_amount"] == round(25002.5 * 0.12, 2) and q2["gst_mode"] == "IGST"
        assert q1["customer"]["company"] == "TEST_Co" and q1["gstin"] == "27ABCDE1234F1Z5" and "_id" not in q1
        lst = requests.get(f"{API}/admin/leads/{lead_id}/quotes", headers=H(tokens["admin"]), timeout=10)
        assert lst.status_code == 200 and {q1["id"], q2["id"]} <= {q["id"] for q in lst.json()}
        for q in (q1, q2):
            p = requests.get(f"{API}/admin/quotes/{q['id']}/pdf", headers=H(tokens["admin"]), timeout=30)
            assert p.status_code == 200 and p.headers["content-type"].startswith("application/pdf") and p.content[:4] == b"%PDF"
            assert q["number"].replace("/", "-") in p.headers.get("content-disposition", "")

    def test_404s(self, tokens):
        assert mk(tokens, "nope-" + uuid.uuid4().hex).status_code == 404
        assert requests.get(f"{API}/admin/quotes/nope/pdf", headers=H(tokens["admin"]), timeout=10).status_code == 404

    @pytest.mark.parametrize("body", [
        {**BODY, "items": []},
        {**BODY, "items": [{**BODY["items"][0], "qty": 0}]},
        {**BODY, "items": [{**BODY["items"][0], "qty": -1}]},
        {**BODY, "gst_percent": 29},
        {**BODY, "gst_mode": "VAT"},
    ])
    def test_validation_422(self, tokens, lead_id, body):
        assert mk(tokens, lead_id, body).status_code == 422
