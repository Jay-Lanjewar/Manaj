"""Emergent-managed Clerk auth, inert until CLERK_PUBLISHABLE_KEY/CLERK_SECRET_KEY
are set: /api/clerk/config for the frontend or app, the /api/__clerk production relay
(zero DNS per app), and the require_user dependency for protected routes."""

import os
from functools import lru_cache
import ipaddress
from urllib.parse import urlsplit

import jwt
import requests
from fastapi import APIRouter, HTTPException, Request, Response
from requests.adapters import HTTPAdapter
from starlette.concurrency import run_in_threadpool
from urllib3.util.retry import Retry


CLERK_FRONTEND_API = "https://frontend-api.clerk.dev"
CLERK_BACKEND_API = "https://api.clerk.com/v1"
PROXY_PATH = "/api/__clerk"

# Per-hop headers are never relayed; requests decodes the body, so its encoding goes too.
_HOP_HEADERS = {
    "host",
    "connection",
    "keep-alive",
    "transfer-encoding",
    "te",
    "trailer",
    "upgrade",
    "proxy-authorization",
    "proxy-authenticate",
}

_REQUEST_HEADERS_TO_DROP = _HOP_HEADERS | {
    "content-length",
}

_RESPONSE_HEADERS_TO_DROP = _HOP_HEADERS | {
    "content-length",
    "content-encoding",
}

clerk_router = APIRouter(prefix="/api")
_http = requests.Session()
# Clerk's edge closes idle keep-alive connections; retry idempotent calls on a dropped one.
_retry = Retry(total=2, connect=2, read=2, status=0, backoff_factor=0.1,
               allowed_methods=frozenset({"GET", "HEAD", "OPTIONS"}))
_http.mount("https://", HTTPAdapter(pool_maxsize=40, max_retries=_retry))  # matches the threadpool size


def _publishable_key() -> str:
    return os.environ.get("CLERK_PUBLISHABLE_KEY", "")


def _secret_key() -> str:
    return os.environ.get("CLERK_SECRET_KEY", "")


def _is_production() -> bool:
    # Only production instances are served through the /api/__clerk proxy.
    return _publishable_key().startswith("pk_live_")


def _client_ip(request: Request) -> str:
    raw_ip = request.headers.get("cf-connecting-ip", "").strip()

    try:
        return str(ipaddress.ip_address(raw_ip))
    except ValueError:
        raise HTTPException(
            status_code=503,
            detail="Original client IP unavailable",
        )


@clerk_router.get("/clerk/config")
def clerk_config():
    """What the frontend or app needs to start Clerk (the publishable key is public)."""
    key = _publishable_key()
    return {
        "enabled": bool(key and _secret_key()),
        "publishable_key": key,
        "proxy_url": PROXY_PATH if _is_production() else "",
    }


@clerk_router.api_route("/__clerk/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def clerk_proxy(path: str, request: Request):
    """Relay Clerk's Frontend API through this app's own domain."""
    if not _is_production():
        raise HTTPException(status_code=404)
    proxy_url = os.environ.get("CLERK_PROXY_URL", "").strip()
    parsed_proxy_url = urlsplit(proxy_url)

    if (
        parsed_proxy_url.scheme != "https"
        or not parsed_proxy_url.netloc
        or parsed_proxy_url.path.rstrip("/") != PROXY_PATH
        or parsed_proxy_url.query
        or parsed_proxy_url.fragment
    ):
        raise HTTPException(
            status_code=503,
            detail="Clerk proxy URL is not configured correctly",
        )

    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in _REQUEST_HEADERS_TO_DROP
    }
    headers["Clerk-Proxy-Url"] = proxy_url
    headers["Clerk-Secret-Key"] = _secret_key()
    headers["X-Forwarded-For"] = _client_ip(request)
    headers["Accept-Encoding"] = "gzip"

    body = await request.body()
    req_kwargs = dict(
        params=list(request.query_params.multi_items()),
        headers=headers,
        data=body,
        allow_redirects=False,
        timeout=30,
    )
    try:
        upstream = await run_in_threadpool(
            _http.request,
            request.method,
            f"{CLERK_FRONTEND_API}/{path}",
            **req_kwargs,
        )
    except requests.RequestException:
        # Do not retry non-idempotent Clerk requests.
        return Response(status_code=502)
    response = Response(content=upstream.content, status_code=upstream.status_code)
    raw = upstream.raw.headers
    for name in {n.lower() for n in raw.keys()} - _RESPONSE_HEADERS_TO_DROP:
        # getlist keeps every Set-Cookie separate; joining them breaks sessions.
        for value in raw.getlist(name):
            response.raw_headers.append((name.encode(), value.encode()))
    return response


@lru_cache(maxsize=1)
def _jwks_client(secret_key: str) -> jwt.PyJWKClient:
    # Caches Clerk's signing keys and refetches when it meets a new key id.
    return jwt.PyJWKClient(
        f"{CLERK_BACKEND_API}/jwks",
        # Clerk's edge rejects urllib's default User-Agent (Cloudflare 1010).
        headers={"Authorization": f"Bearer {secret_key}", "User-Agent": "emergent-clerk-auth"},
        lifespan=3600,
        timeout=10,
    )


def verify_session_token(token: str) -> dict:
    """Verify Clerk session signature and authorized frontend origin."""
    try:
        key = _jwks_client(_secret_key()).get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key=key,
            algorithms=["RS256"],
            leeway=5,
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session",
        )

    authorized_party = claims.get("azp")

    if authorized_party is not None:
        allowed_parties = {
            origin.strip()
            for origin in os.environ.get(
                "CLERK_AUTHORIZED_PARTIES", ""
            ).split(",")
            if origin.strip()
        }

        if not allowed_parties or any("*" in origin for origin in allowed_parties):
            raise HTTPException(
                status_code=503,
                detail="Clerk authorized parties are not configured correctly",
            )

        if not isinstance(authorized_party, str) or authorized_party not in allowed_parties:
            raise HTTPException(
                status_code=401,
                detail="Invalid or unauthorized session origin",
            )

    return claims


def require_user(request: Request) -> dict:
    """FastAPI dependency: the signed-in user from `Authorization: Bearer`
    (frontend or app getToken()) or Clerk's `__session` cookie; user["user_id"] is stable."""
    if not _secret_key():
        raise HTTPException(status_code=503, detail="Clerk is not configured")
    auth = request.headers.get("authorization", "")
    token = auth[7:] if auth.lower().startswith("bearer ") else request.cookies.get("__session", "")
    if not token:
        raise HTTPException(status_code=401, detail="Not signed in")
    claims = verify_session_token(token)
    return {"user_id": claims["sub"], "session_id": claims.get("sid"), "claims": claims}
