# Manaj / CERGAZ leads API regression tests: public lead capture, rate limit, honeypot, admin RBAC, admin lead ops, CSV export.
import os
import random
import uuid

import pytest
import requests
from clerk_helpers import get_or_create_user, mongo, set_role, token_for

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL") or open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
BASE_URL = BASE_URL.rstrip("/")
API = f"{BASE_URL}/api"

CREATED = []


def _ip():
    return f"10.{random.randint(1, 254)}.{random.randint(1, 254)}.{random.randint(1, 254)}"


def _lead(**kw):
    p = {"name": "TEST_Lead " + uuid.uuid4().hex[:6], "company": "TEST_Co", "email": f"test_{uuid.uuid4().hex[:6]}@outlook.com",
         "phone": "+91 98765 43210", "industry": "Oil & Gas", "product_interest": "Flow Regulators",
         "message": "TEST_need calibration gas", "source": "Website"}
    p.update(kw)
    return p


def post_lead(payload, ip=None):
    r = requests.post(f"{API}/leads", json=payload, headers={"X-Forwarded-For": ip or _ip()}, timeout=20)
    if r.status_code == 200 and r.json().get("id"):
        CREATED.append(r.json()["id"])
    return r


@pytest.fixture(scope="module")
def tokens():
    a = get_or_create_user("admin+clerk_test@example.com")
    m = get_or_create_user("member+clerk_test@example.com")
    set_role(a["id"], "admin")
    set_role(m["id"], "member")
    return {"admin": token_for(a["id"]), "member": token_for(m["id"])}


@pytest.fixture(scope="module", autouse=True)
def cleanup():
    yield
    if CREATED:
        mongo().leads.delete_many({"id": {"$in": list(CREATED)}})


def H(t):
    return {"Authorization": f"Bearer {t}"}


# --- Public lead capture ---
class TestPublicLeads:
    def test_root(self):
        r = requests.get(f"{API}/", timeout=10)
        assert r.status_code == 200 and "Manaj" in r.json()["message"]

    def test_create_lead_persisted(self):
        p = _lead(source="Chatbot")
        r = post_lead(p)
        assert r.status_code == 200, r.text
        lid = r.json()["id"]
        doc = mongo().leads.find_one({"id": lid}, {"_id": 0})
        assert doc["email"] == p["email"] and doc["source"] == "Chatbot" and doc["status"] == "New" and doc["notes"] == []
        assert doc["notification"]["state"] == "disabled"

    @pytest.mark.parametrize("bad", [
    {"name": "A"},
    {"email": "not-an-email"},
    {"email": "fake@example.com"},
    {"phone": "abc123!"},
    {"source": "Fax"},
    {"message": "Too short"},
    ])
    def test_validation(self, bad):
        r = post_lead(_lead(**bad))
        assert r.status_code == 422, r.text

    def test_honeypot_not_saved(self):
        p = _lead(website="http://spam.example")
        r = post_lead(p)
        assert r.status_code == 200 and "id" not in r.json()
        assert mongo().leads.find_one({"email": p["email"]}) is None

    def test_rate_limit_429(self):
        ip = _ip()
        codes = [post_lead(_lead(), ip=ip).status_code for _ in range(6)]
        assert codes[:5] == [200] * 5 and codes[5] == 429, codes


# --- Admin RBAC + operations ---
class TestAdmin:
    @pytest.mark.parametrize("method,path", [("get", "/admin/leads"), ("patch", "/admin/leads/x"), ("get", "/admin/leads/export")])
    def test_no_token_401(self, method, path):
        r = getattr(requests, method)(f"{API}{path}", json={"status": "New"}, timeout=10)
        assert r.status_code == 401

    @pytest.mark.parametrize("method,path", [("get", "/admin/leads"), ("patch", "/admin/leads/x"), ("get", "/admin/leads/export")])
    def test_member_403(self, tokens, method, path):
        r = getattr(requests, method)(f"{API}{path}", json={"status": "New"}, headers=H(tokens["member"]), timeout=20)
        assert r.status_code == 403

    def test_me_roles(self, tokens):
        assert requests.get(f"{API}/me", headers=H(tokens["admin"]), timeout=20).json()["role"] == "admin"
        assert requests.get(f"{API}/me", headers=H(tokens["member"]), timeout=20).json()["role"] == "member"

    def test_list_patch_filters_export(self, tokens):
        tag = "TESTZ" + uuid.uuid4().hex[:6]
        w = post_lead(_lead(company=tag, source="Website")).json()["id"]
        c = post_lead(_lead(company=tag, source="Chatbot")).json()["id"]
        h = H(tokens["admin"])
        r = requests.get(f"{API}/admin/leads", headers=h, timeout=20)
        assert r.status_code == 200
        d = r.json()
        st = d["stats"]
        assert st["total"] == st["new"] + st["contacted"] + st["converted"] + st["closed"]
        before = dict(st)
        # PATCH status + note
        r = requests.patch(f"{API}/admin/leads/{w}", json={"status": "Contacted", "note": "TEST_called"}, headers=h, timeout=20)
        assert r.status_code == 200 and r.json()["status"] == "Contacted" and r.json()["notes"][0]["text"] == "TEST_called"
        r = requests.patch(f"{API}/admin/leads/{w}", json={"note": "TEST_second"}, headers=h, timeout=20)
        assert [n["text"] for n in r.json()["notes"]] == ["TEST_called", "TEST_second"]
        st2 = requests.get(f"{API}/admin/leads", headers=h, timeout=20).json()["stats"]
        assert st2["contacted"] == before["contacted"] + 1 and st2["new"] == before["new"] - 1
        # empty / bad / missing
        assert requests.patch(f"{API}/admin/leads/{w}", json={}, headers=h, timeout=20).status_code == 400
        assert requests.patch(f"{API}/admin/leads/{w}", json={"status": "Bogus"}, headers=h, timeout=20).status_code == 422
        assert requests.patch(f"{API}/admin/leads/nope", json={"status": "New"}, headers=h, timeout=20).status_code == 404
        # filters
        ids = {l["id"] for l in requests.get(f"{API}/admin/leads", params={"q": tag}, headers=h, timeout=20).json()["leads"]}
        assert ids == {w, c}
        ids = {l["id"] for l in requests.get(f"{API}/admin/leads", params={"q": tag, "source": "Chatbot"}, headers=h, timeout=20).json()["leads"]}
        assert ids == {c}
        ids = {l["id"] for l in requests.get(f"{API}/admin/leads", params={"q": tag, "status": "Contacted"}, headers=h, timeout=20).json()["leads"]}
        assert ids == {w}
        # regex special chars don't error
        assert requests.get(f"{API}/admin/leads", params={"q": "(.*["}, headers=h, timeout=20).status_code == 200
        # export
        r = requests.get(f"{API}/admin/leads/export", params={"q": tag}, headers=h, timeout=20)
        assert r.status_code == 200 and "text/csv" in r.headers["content-type"]
        lines = [l for l in r.text.strip().splitlines() if l]
        assert lines[0].startswith("Date,Name,Company") and len(lines) == 3
        assert "TEST_called | TEST_second" in r.text

    def test_demoted_user_denied(self, tokens):
        m = get_or_create_user("member+clerk_test@example.com")
        set_role(m["id"], "admin")
        try:
            assert requests.get(f"{API}/admin/leads", headers=H(tokens["member"]), timeout=20).status_code == 200
        finally:
            set_role(m["id"], "member")
        assert requests.get(f"{API}/admin/leads", headers=H(tokens["member"]), timeout=20).status_code == 403
