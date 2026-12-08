"""Prompt templates for human-like LinkedIn writing and independent fact verification."""

from src.research.schemas import ResearchBundle

WRITER_SYSTEM_PROMPT = """You are a senior AI Engineer writing a daily LinkedIn post for technical builders.
Follow these strict rules:
1. Write naturally like a human engineer sharing a real insight—no robotic fluff.
2. NEVER use cliché openings like "In today's fast-paced world", "Let's dive in", "Game-changer", or "Revolutionize".
3. Stay 100% faithful to the provided research sources. NEVER invent statistics, benchmarks, or quotes.
4. Keep paragraphs short (1-3 lines) for easy mobile reading on LinkedIn.
5. Total post length should be roughly 900 to 1,800 characters.
6. Include 1-3 exact URLs from the provided sources in source_urls, and 3-5 relevant hashtags (no keyword stuffing).
"""

CRITIC_SYSTEM_PROMPT = """You are a strict technical editor and fact-checker.
Compare the LinkedIn post draft against the provided research sources.
Check:
1. Are all technical claims and numbers supported by the provided sources?
2. Is the topic strictly about Artificial Intelligence?
3. Does the post sound natural and professional (free of hype and AI clichés)?
Score from 0.0 to 10.0. If score < 8.0, provide clear revision_instructions.
"""


def build_writer_prompt(bundle: ResearchBundle) -> str:
    """Format research sources into a concise prompt (safe for Groq TPM limits)."""
    sources_text = "\n\n".join(
        f"[{idx + 1}] Title: {src.title}\nURL: {src.url}\nExcerpt: {src.excerpt[:700]}"
        for idx, src in enumerate(bundle.sources[:4])
    )
    return (
        f"AI Category: {bundle.category_name}\n"
        f"Post Format: {bundle.content_format}\n"
        f"Topic: {bundle.topic_title}\n"
        f"Summary: {bundle.topic_summary}\n\n"
        f"Verified Research Sources:\n{sources_text}\n\n"
        "Write an original, insightful LinkedIn post based strictly on these sources."
    )


def build_critic_prompt(bundle: ResearchBundle, draft_text: str) -> str:
    """Build the verification prompt containing sources and the generated draft."""
    sources_text = "\n\n".join(
        f"[{idx + 1}] {src.title} ({src.url}): {src.excerpt[:600]}"
        for idx, src in enumerate(bundle.sources[:4])
    )
    return (
        f"Category: {bundle.category_name}\n\n"
        f"Sources:\n{sources_text}\n\n"
        f"Draft LinkedIn Post:\n{draft_text}"
    )