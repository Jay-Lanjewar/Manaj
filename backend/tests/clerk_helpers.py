# Clerk test-user helpers (dev instance only). Never prints the secret key.
import json
import os
import urllib.error
import urllib.request

from pymongo import MongoClient


def _env(name):
    if os.environ.get(name):
        return os.environ[name]
    for path in ("/app/backend/.env", "/app/.env"):
        if os.path.exists(path):
            for line in open(path):
                if line.startswith(name + "="):
                    return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit(name + " is not set")


def bapi(path, body=None, method="POST"):
    req = urllib.request.Request("https://api.clerk.com/v1" + path,
                                 data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"Authorization": "Bearer " + _env("CLERK_SECRET_KEY"),
                                          "Content-Type": "application/json", "User-Agent": "emergent-test"})
    return json.load(urllib.request.urlopen(req))


def get_or_create_user(email):
    found = bapi("/users?email_address=" + urllib.request.quote(email), method="GET")
    if found:
        return found[0]
    return bapi("/users", {"email_address": [email], "password": "Test-pass-12345!", "skip_password_checks": True})


def token_for(user_id, secs=1200):
    s = bapi("/sessions", {"user_id": user_id})
    return bapi(f"/sessions/{s['id']}/tokens", {"expires_in_seconds": secs})["jwt"]


def ticket_for(user_id):
    return bapi("/sign_in_tokens", {"user_id": user_id, "expires_in_seconds": 600})["token"]


def mongo():
    return MongoClient(_env("MONGO_URL"))[_env("DB_NAME")]


def set_role(user_id, role):
    mongo().users.update_one({"user_id": user_id}, {"$set": {"role": role, "env": "preview"}}, upsert=True)


if __name__ == "__main__":
    out = {}
    for email, role in (("admin+clerk_test@example.com", "admin"), ("member+clerk_test@example.com", "member")):
        u = get_or_create_user(email)
        set_role(u["id"], role)
        out[role] = {"id": u["id"], "email": email, "token": token_for(u["id"]), "ticket": ticket_for(u["id"])}
    json.dump(out, open("/tmp/clerk_users.json", "w"))
    print({k: (v["id"], v["email"]) for k, v in out.items()})
