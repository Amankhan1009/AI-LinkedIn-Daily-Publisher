"""Buffer GraphQL API client for publishing text + image posts to a LinkedIn Page."""

import logging
import httpx
from src.config import get_settings

logger = logging.getLogger(__name__)
BUFFER_GRAPHQL_URL = "https://api.buffer.com"

CREATE_POST_MUTATION = """
mutation CreateLinkedInPost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess {
      post {
        id
        status
      }
    }
    ... on MutationError {
      message
    }
  }
}
"""


class BufferPublisher:
    """Publishes posts (with optional image URL) via Buffer's GraphQL API."""

    def __init__(
        self,
        api_key: str | None = None,
        channel_id: str | None = None,
        timeout: float = 25.0,
    ) -> None:
        settings = get_settings()
        self.api_key = api_key if api_key is not None else settings.buffer_api_key
        self.channel_id = channel_id if channel_id is not None else settings.buffer_channel_id
        self.timeout = timeout

    def publish_post(self, post_text: str, image_url: str | None = None) -> str:
        """Publish post_text (and optional image_url) via Buffer and return post ID."""
        if not self.api_key or not self.channel_id:
            raise ValueError("BUFFER_API_KEY and BUFFER_CHANNEL_ID must be configured")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        post_input: dict = {
            "text": post_text,
            "channelId": self.channel_id,
            "schedulingType": "automatic",
            "mode": "shareNow",
        }
        if image_url:
            post_input["assets"] = [{"image": {"url": image_url}}]

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                BUFFER_GRAPHQL_URL,
                headers=headers,
                json={"query": CREATE_POST_MUTATION, "variables": {"input": post_input}},
            )
            response.raise_for_status()
            data = response.json()

        if "errors" in data:
            raise RuntimeError(f"Buffer GraphQL error: {data['errors']}")

        result = data.get("data", {}).get("createPost", {})
        if "message" in result:
            raise RuntimeError(f"Buffer rejected post: {result['message']}")

        post_id = result.get("post", {}).get("id", "unknown-buffer-id")
        logger.info("Published to LinkedIn Page via Buffer (id=%s)", post_id)
        return post_id
