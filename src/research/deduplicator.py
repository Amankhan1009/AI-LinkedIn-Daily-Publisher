"""Semantic deduplication using Gemini embeddings and Neon pgvector."""

import logging
from google import genai
from google.genai import types
from src.config import get_settings
from src.db.repository import Repository

logger = logging.getLogger(__name__)


class Deduplicator:
    """Checks candidate topics/posts against historical pgvector embeddings."""

    def __init__(self, api_key: str | None = None, model: str = "gemini-embedding-001") -> None:
        self.api_key = api_key or get_settings().gemini_api_key
        self.model = model

    def embed_text(self, text: str) -> list[float]:
        """Generate a 768-dimensional embedding vector for text."""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not configured for embeddings")
        if not text.strip():
            raise ValueError("Cannot embed empty text")

        client = genai.Client(api_key=self.api_key)
        response = client.models.embed_content(
            model=self.model,
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        return list(response.embeddings[0].values)

    def is_duplicate(
        self,
        repo: Repository,
        text: str,
        threshold: float = 0.82,
        days_back: int = 90,
    ) -> tuple[bool, list[float]]:
        """Return (is_duplicate, embedding) by comparing against recent Neon posts."""
        embedding = self.embed_text(text)
        matches = repo.find_similar_posts(embedding=embedding, threshold=threshold, days_back=days_back)
        if matches:
            top = matches[0]
            logger.warning(
                "Duplicate detected (similarity=%.3f with post_id=%s)",
                top["similarity"],
                top["id"],
            )
            return True, embedding
        return False, embedding