# 04 — Agent & Pipeline Architecture

## Why a Deterministic Pipeline Instead of a Multi-Agent Swarm
A multi-agent swarm introduces unnecessary latency, token overhead, and non-deterministic failure modes for a 1-post/day job. Instead, we use a **deterministic Python pipeline** with **PydanticAI** for strict structured outputs and a single bounded revision loop.

## Pipeline Stage Responsibilities
1. **Category & Format Selector (Deterministic):** Queries Neon for the least-recently-used category past its cooldown and picks a non-repeating content format.
2. **Researcher (Tool-Driven):** Queries Tavily Search + arXiv/RSS feeds and normalizes 3–5 credible excerpts with URLs.
3. **Deduplicator (Vector + SQL):** Embeds the candidate topic (`text-embedding-004`) and checks `pgvector` cosine similarity against the last 90 days of `posts`.
4. **Writer Stage (LLM):** Generates a `LinkedInPostDraft` Pydantic model using **Gemini 2.5 Flash** (fallback: **Groq `openai/gpt-oss-120b`**).
5. **Quality Gate (Deterministic + Single LLM Critic):**
   - Deterministic Python checks: character bounds, 3–5 hashtags, banned-phrase filter, HTTP `200` URL checks.
   - Single independent LLM Critic: scores factual grounding against retrieved excerpts (`0–10`). Triggers at most 1 revision if score `< 8`.
