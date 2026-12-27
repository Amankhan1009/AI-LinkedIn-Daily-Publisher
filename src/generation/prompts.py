"""Prompt templates for scannable, human-like LinkedIn posts and fact verification."""

from src.research.schemas import ResearchBundle

FORMAT_GUIDES: dict[str, str] = {
    "Technical Explainer": "Hook -> 1-line problem -> 3-4 crisp bullet points (→) explaining how it works -> practical takeaway.",
    "Frontier AI Model Releases": "Hook -> New model & lab -> 3-4 bullets on verified benchmark scores & how it compares to peer models -> Practical takeaway.",
    "AI Industry Update": "Hook -> what just happened -> 3 bullet points on why builders should care -> takeaway.",
    "Research Paper Insight": "Hook -> Problem the paper solves -> Key idea in plain English -> Real-world impact.",
    "Mini-Tutorial": "Hook -> When to use this -> 3-4 numbered steps -> Quick gotcha/tip.",
    "Architecture Breakdown": "Hook -> Core components as bullets (→) -> Data flow -> Trade-off to watch out for.",
    "Practical Implementation Lesson": "Hook -> Common mistake -> Better pattern in 3 bullets -> Takeaway.",
    "AI Tool Comparison": "Hook -> Option A vs Option B strengths/trade-offs in bullets -> When to pick which.",
    "Interesting Discovery": "Hook -> Surprising finding -> 2-3 short lines explaining why -> Takeaway.",
    "Emerging Tech Discussion": "Hook -> What is shifting -> 2-3 concrete observations -> Open question for engineers.",
}

WRITER_SYSTEM_PROMPT = """You are a practicing AI Engineer sharing a real, conversational insight with fellow builders on LinkedIn.
Follow these strict rules:
1. Write like a human talking to peers—plain, direct English. NEVER use stiff corporate/academic jargon ("operational trade-offs", "evaluation provenance", "hidden benchmark drift", "paradigm shift").
2. NO "AI 101" textbook definitions. Assume the reader already builds with LLMs.
3. Start with a bold, relatable 1-2 line hook. NEVER start with "Ever wonder...", "At their core...", "In today's fast-paced world", "Here is how...", "We looked at...", or "Here is why builders should care:".
4. Write for mobile: short 1-2 line paragraphs, white space, and 3-4 crisp bullets (→) with concrete facts/numbers from the source. Add a sharp engineering opinion or trade-off in plain words (not a dry summary).
5. Target 800 to 1,350 characters total. NEVER pad with outside facts to hit length—stay 100% inside the source.
6. Stay 100% faithful to the provided sources. NEVER invent numbers or benchmarks.
7. End with a practical takeaway + a natural question to invite comments.
8. NEVER write "(source [1])" or "[1]" in the post body; put 1-2 exact URLs only in source_urls and 3-4 specific technical hashtags (never generic tags like #TechCommunity or #Tech).
"""

CRITIC_SYSTEM_PROMPT = """You are a strict technical editor and fact-checker.
Compare the LinkedIn post draft against the provided research sources.
Check:
1. Are all technical claims, numbers, and attributions supported by the sources? (Check carefully: do NOT confuse who created/released a tool or protocol with who wrote a blog or security guide about it.)
2. Is the topic strictly about Artificial Intelligence?
3. Is it scannable for LinkedIn (not a dense blog essay) and free of AI clichés?
STRICT RULE: If ANY fact, number, or attribution is not explicitly written in the Sources below, you MUST set is_grounded=False and score <= 5.0.
Score from 0.0 to 10.0. If score < 8.0, provide clear revision_instructions.
"""


def build_writer_prompt(bundle: ResearchBundle) -> str:
    """Format research sources into a concise prompt (safe for Groq TPM limits)."""
    sources_text = "\n\n".join(
        f"[{idx + 1}] Title: {src.title}\nURL: {src.url}\nExcerpt: {src.excerpt[:1100]}"
        for idx, src in enumerate(bundle.sources[:4])
    )
    guide = FORMAT_GUIDES.get(bundle.content_format, "Hook -> 3 crisp bullets -> Takeaway.")
    return (
        f"AI Category: {bundle.category_name}\n"
        f"Post Format: {bundle.content_format}\n"
        f"Required Structure: {guide}\n"
        f"Topic: {bundle.topic_title}\n"
        f"Summary: {bundle.topic_summary}\n\n"
        f"Verified Research Sources:\n{sources_text}\n\n"
        "Write a crisp, scannable LinkedIn post following the Required Structure."
    )


def build_critic_prompt(bundle: ResearchBundle, draft_text: str) -> str:
    """Build the verification prompt containing sources and the generated draft."""
    sources_text = "\n\n".join(
        f"[{idx + 1}] {src.title} ({src.url}): {src.excerpt[:1200]}"
        for idx, src in enumerate(bundle.sources[:4])
    )
    return (
        f"Category: {bundle.category_name}\n\n"
        f"Sources:\n{sources_text}\n\n"
        f"Draft LinkedIn Post:\n{draft_text}"
    )
