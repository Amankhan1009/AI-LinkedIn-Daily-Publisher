"""Lightweight FastAPI OAuth callback server for mobile LinkedIn re-authentication."""

import hashlib
import hmac
import secrets
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from src.config import get_settings
from src.db.connection import get_connection
from src.db.repository import Repository
from src.utils.security import encrypt_token
from src.utils.telegram_notifier import TelegramNotifier

app = FastAPI(title="LinkedAI Daily Mobile OAuth")

LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
LINKEDIN_USERINFO_URL = "https://api.linkedin.com/v2/userinfo"
SCOPES = "openid profile w_member_social"


def sign_state(secret: str, nonce: str | None = None, ts: int | None = None) -> str:
    """Create an HMAC-signed OAuth state token valid for 15 minutes."""
    nonce = nonce or secrets.token_urlsafe(12)
    ts = ts or int(time.time())
    payload = f"{nonce}.{ts}"
    sig = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return f"{payload}.{sig}"


def verify_state(state: str, secret: str, max_age_seconds: int = 900) -> bool:
    """Verify HMAC signature and freshness of OAuth state."""
    parts = state.split(".")
    if len(parts) != 3:
        return False
    nonce, ts_str, sig = parts
    if not ts_str.isdigit():
        return False
    if int(time.time()) - int(ts_str) > max_age_seconds:
        return False
    expected = sign_state(secret, nonce=nonce, ts=int(ts_str)).split(".")[2]
    return hmac.compare_digest(sig, expected)


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint for Render."""
    return {"status": "ok"}


@app.get("/auth/linkedin/login")
def linkedin_login(key: str = Query(..., description="Shared OAUTH_LOGIN_SECRET")) -> RedirectResponse:
    """Redirect mobile browser to LinkedIn OAuth consent screen."""
    settings = get_settings()
    if not settings.oauth_login_secret or not hmac.compare_digest(key, settings.oauth_login_secret):
        raise HTTPException(status_code=403, detail="Invalid login key")

    state = sign_state(settings.oauth_login_secret)
    params = urlencode(
        {
            "response_type": "code",
            "client_id": settings.linkedin_client_id,
            "redirect_uri": settings.linkedin_redirect_uri,
            "state": state,
            "scope": SCOPES,
        }
    )
    return RedirectResponse(url=f"{LINKEDIN_AUTH_URL}?{params}")


@app.get("/auth/linkedin/callback", response_class=HTMLResponse)
def linkedin_callback(code: str = Query(...), state: str = Query(...)) -> HTMLResponse:
    """Exchange authorization code for 60-day access token and store encrypted in Neon."""
    settings = get_settings()
    if not verify_state(state, settings.oauth_login_secret):
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")

    with httpx.Client(timeout=20.0) as client:
        token_resp = client.post(
            LINKEDIN_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": settings.linkedin_redirect_uri,
                "client_id": settings.linkedin_client_id,
                "client_secret": settings.linkedin_client_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        token_resp.raise_for_status()
        token_data = token_resp.json()

        access_token = token_data["access_token"]
        expires_in = int(token_data.get("expires_in", 5184000))
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)

        userinfo_resp = client.get(
            LINKEDIN_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        userinfo_resp.raise_for_status()
        person_id = userinfo_resp.json()["sub"]

    member_urn = f"urn:li:person:{person_id}"
    encrypted = encrypt_token(access_token, settings.token_encryption_key)

    with get_connection() as conn:
        repo = Repository(conn)
        repo.upsert_oauth_token(
            provider="linkedin",
            member_urn=member_urn,
            encrypted_access_token=encrypted,
            expires_at=expires_at,
        )

    TelegramNotifier().send_message(
        f"LinkedAI Daily: LinkedIn OAuth renewed successfully! Valid for {expires_in // 86400} days."
    )
    return HTMLResponse("<h2>Success! LinkedIn token renewed for 60 days. You can close this tab.</h2>")

@app.get("/cards/{card_id}.png")
def get_card_image(card_id: str) -> Response:
    """Serve a generated Takeaway Card PNG from Neon PostgreSQL."""
    with get_connection() as conn:
        png_bytes = Repository(conn).get_card(card_id)
    if not png_bytes:
        raise HTTPException(status_code=404, detail="Card not found")
    return Response(content=png_bytes, media_type="image/png")
