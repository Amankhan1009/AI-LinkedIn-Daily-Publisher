"""Pydantic models for research sources and bundles."""

from urllib.parse import urlparse
from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    """Normalized research source returned by Tavily or arXiv."""

    title: str
    url: str
    excerpt: str
    score: float = 0.0
    source_type: str = "web"

    @property
    def domain(self) -> str:
        """Extract clean domain name from URL."""
        return urlparse(self.url).netloc.replace("www.", "") or "unknown"


class ResearchBundle(BaseModel):
    """Complete research context passed to content generation."""

    category_id: int
    category_name: str
    content_format: str
    topic_title: str
    topic_summary: str
    sources: list[SearchResult] = Field(default_factory=list)