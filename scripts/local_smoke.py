"""Smoke checks for the disposable Phase 3 database and loopback API only."""
import copy
import time

import requests
from pymongo import MongoClient

BASE = "http://127.0.0.1:8002"
DB = "manaj_phase3_local"


def main():
    for _ in range(30):
        try:
            ready = requests.get(BASE + "/api/health/ready", timeout=2)
            if ready.status_code == 200:
                break
        except requests.RequestException:
            pass
        time.sleep(1)
    else:
        raise RuntimeError("Local API did not become ready")

    assert requests.get(BASE + "/api/health/live", timeout=5).status_code == 200
    public = requests.get(BASE + "/api/content/public", timeout=5)
    public.raise_for_status()
    content = public.json()
    assert all(p["visible"] for p in content["products"])
    with MongoClient("mongodb://127.0.0.1:27028", serverSelectionTimeoutMS=3000) as client:
        db = client[DB]
        draft = copy.deepcopy(content)
        draft["home"]["heading"] = "Unpublished local test"
        db.site_content.replace_one({"_id": "draft"}, {"_id": "draft", "content": draft}, upsert=True)
        assert requests.get(BASE + "/api/content/public", timeout=5).json()["home"]["heading"] != draft["home"]["heading"]
        published = copy.deepcopy(content)
        published["home"]["heading"] = "Published local test"
        db.site_content.replace_one({"_id": "published"}, {"_id": "published", "content": published}, upsert=True)
        assert requests.get(BASE + "/api/content/public", timeout=5).json()["home"]["heading"] == published["home"]["heading"]
        response = requests.post(BASE + "/api/leads", json={
            "name": "Local Phase 3", "email": "phase3@example.com", "message": "Local smoke check",
        }, timeout=10)
        response.raise_for_status()
        lead = db.leads.find_one({"id": response.json()["id"]})
        assert lead and lead["notification"]["state"] == "skipped"
    print("Health, readiness, published content, draft isolation and enquiry persistence passed.")


if __name__ == "__main__":
    main()
