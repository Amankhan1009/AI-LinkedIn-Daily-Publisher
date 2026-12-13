"""Tavily Search API client for up-to-date AI web research."""

import logging
import httpx
from src.config import get_settings
from src.research.schemas import SearchResult

logger = logging.getLogger(__name__)
TAVILY_SEARCH_URL = "https://api.tavily.com/search"


class TavilyClient:
    """Wrapper around Tavily's REST search endpoint."""

    def __init__(self, api_key: str | None = None, timeout: float = 20.0) -> None:
        self.api_key = api_key or get_settings().tavily_api_key
        self.timeout = timeout

    def search(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",
        days: int = 7,
        topic: str = "general",
        include_domains: list[str] | None = None,
    ) -> list[SearchResult]:
        """Execute a Tavily search and return normalized SearchResult items."""
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY is not configured")

        payload = {
            "api_key": self.api_key,
            "query": query,
            "max_results": max_results,
            "search_depth": search_depth,
            "days": days,
            "topic": topic,
            **({"include_domains": include_domains} if include_domains else {}),
            "include_answer": False,
            "exclude_domains": ["linkedin.com", "quora.com", "pinterest.com", "wikipedia.org", "x.com", "twitter.com", "reddit.com"],
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(TAVILY_SEARCH_URL, json=payload)
            response.raise_for_status()
            data = response.json()

        results: list[SearchResult] = []
        for item in data.get("results", []):
            url = item.get("url", "").strip()
            content = item.get("content", "").strip()
            title = item.get("title", "").strip()
            if url and content:
                results.append(
                    SearchResult(
                        title=title or url,
                        url=url,
                        excerpt=content[:1500],
                        score=float(item.get("score", 0.0)),
                        source_type="web",
                    )
                )

        logger.info("Tavily returned %d valid results for query: %s", len(results), query)
        return results