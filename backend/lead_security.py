import logging
import os

import httpx
from fastapi import HTTPException


logger = logging.getLogger(__name__)

TURNSTILE_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


async def verify_turnstile(token: str) -> None:
    required = (
        os.environ.get("TURNSTILE_REQUIRED", "false").lower() == "true"
    )

    if not required:
        return

    secret = os.environ.get("TURNSTILE_SECRET_KEY", "")

    if not secret:
        raise RuntimeError("Turnstile secret key is not configured")

    if not token or len(token) > 2048:
        raise HTTPException(
            400,
            "Please complete the bot verification.",
        )

    try:
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.post(
                TURNSTILE_URL,
                data={
                    "secret": secret,
                    "response": token,
                },
            )
            response.raise_for_status()
            result = response.json()

    except (httpx.HTTPError, ValueError):
        logger.warning("Turnstile verification service unavailable")
        raise HTTPException(
            503,
            "Bot verification is temporarily unavailable. Please try again.",
        )

    if not result.get("success"):
        raise HTTPException(
            400,
            "Bot verification failed. Please try again.",
        )

    expected_hostname = os.environ.get(
        "TURNSTILE_HOSTNAME", ""
    ).strip()

    if (
        expected_hostname
        and result.get("hostname") != expected_hostname
    ):
        raise HTTPException(
            400,
            "Invalid verification origin.",
        )