"""Buffer GraphQL API client for publishing to a separate LinkedIn Page."""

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
    """Publishes posts to a connected LinkedIn Page via Buffer's GraphQL API."""

    def __init__(
        self,
        api_key: str | None = None,
        channel_id: str | None = None,
        timeout: float = 20.0,
    ) -> None:
        settings = get_settings()
        self.api_key = api_key if api_key is not None else settings.buffer_api_key
        self.channel_id = channel_id if channel_id is not None else settings.buffer_channel_id
        self.timeout = timeout

    def publish_post(self, post_text: str) -> str:
        """Publish post_text immediately via Buffer and return the Buffer post ID."""
        if not self.api_key or not self.channel_id:
            raise ValueError("BUFFER_API_KEY and BUFFER_CHANNEL_ID must be configured")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "query": CREATE_POST_MUTATION,
            "variables": {
                "input": {
                    "text": post_text,
                    "channelId": self.channel_id,
                    "schedulingType": "automatic",
                    "mode": "shareNow",
                }
            },
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(BUFFER_GRAPHQL_URL, headers=headers, json=payload)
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