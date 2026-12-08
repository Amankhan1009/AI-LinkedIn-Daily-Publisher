"""Official LinkedIn Posts API client (/rest/posts)."""

import logging
from datetime import datetime, timezone
import httpx
from src.config import get_settings
from src.db.repository import Repository
from src.utils.security import decrypt_token

logger = logging.getLogger(__name__)
LINKEDIN_POSTS_URL = "https://api.linkedin.com/rest/posts"


class LinkedInTokenExpiredError(RuntimeError):
    """Raised when the LinkedIn access token is missing, expired, or rejected (401)."""


class LinkedInPublisher:
    """Publishes text posts to a personal LinkedIn profile via Posts API."""

    def __init__(self, api_version: str = "202610", timeout: float = 20.0) -> None:
        self.api_version = api_version
        self.timeout = timeout

    def publish_post(self, repo: Repository, post_text: str) -> str:
        """Publish post_text to LinkedIn and return the created Post URN."""
        token_row = repo.get_oauth_token(provider="linkedin")
        if not token_row:
            raise LinkedInTokenExpiredError("No LinkedIn OAuth token found in database.")

        expires_at = token_row["expires_at"]
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            raise LinkedInTokenExpiredError("LinkedIn OAuth token has expired. Re-authenticate via mobile link.")

        encryption_key = get_settings().token_encryption_key
        access_token = decrypt_token(token_row["encrypted_access_token"], encryption_key)
        author_urn = token_row["member_urn"]

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "Linkedin-Version": self.api_version,
        }
        payload = {
            "author": author_urn,
            "commentary": post_text,
            "visibility": "PUBLIC",
            "distribution": {
                "feedDistribution": "MAIN_FEED",
                "targetEntities": [],
                "thirdPartyDistributionChannels": [],
            },
            "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False,
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(LINKEDIN_POSTS_URL, headers=headers, json=payload)
            if response.status_code == 401:
                raise LinkedInTokenExpiredError("LinkedIn API returned 401 Unauthorized.")
            response.raise_for_status()

        post_urn = response.headers.get("x-restli-id", "unknown-urn")
        logger.info("Published LinkedIn post successfully (urn=%s)", post_urn)
        return post_urn