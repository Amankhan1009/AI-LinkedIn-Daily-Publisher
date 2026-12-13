import re
"""Pydantic models for generated LinkedIn posts and quality checks."""

from pydantic import BaseModel, Field


class LinkedInPostDraft(BaseModel):
    """Structured output produced by the post writer."""

    hook: str = Field(description="1-2 punchy opening lines")
    body: str = Field(description="Main technical insight in short paragraphs")
    takeaway: str = Field(description="Practical takeaway for engineers/builders")
    hashtags: list[str] = Field(min_length=2, max_length=5)
    source_urls: list[str] = Field(min_length=1, max_length=3)

    def render_full_post(self) -> str:
        """Assemble the final LinkedIn post text with sources and hashtags."""
        clean_tags = [tag if tag.startswith("#") else f"#{tag}" for tag in self.hashtags]
        sources_block = "\n".join(f"• {url}" for url in self.source_urls)
        hashtags_line = " ".join(clean_tags)
        clean = lambda s: re.sub(r"\s*\(?(?:source\s*)?\[\d+\]\)?", "", s).replace("**", "").strip()
        return (
            f"{clean(self.hook)}\n\n"
            f"{clean(self.body)}\n\n"
            f"{clean(self.takeaway)}\n\n"
            f"Sources:\n{sources_block}\n\n"
            f"{hashtags_line}"
        ).strip()


class CriticEvaluation(BaseModel):
    """Structured evaluation returned by the independent Critic LLM."""

    score: float = Field(ge=0.0, le=10.0)
    is_grounded: bool
    is_ai_relevant: bool
    issues: list[str] = Field(default_factory=list)
    revision_instructions: str = ""


class QualityCheckResult(BaseModel):
    """Final result of deterministic checks + LLM Critic review."""

    passed: bool
    deterministic_errors: list[str] = Field(default_factory=list)
    critic: CriticEvaluation | None = None
    provider_used: str = ""