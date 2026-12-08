# Research Summary

Stage 0 technical investigation confirmed that an autonomous, production-quality AI LinkedIn Daily Publisher can operate at **\$0/month** with **no credit card required** using:
- **Pipeline:** Python + PydanticAI (deterministic stages + single LLM Critic).
- **LLMs:** Google Gemini 2.5 Flash (primary) + Groq `openai/gpt-oss-120b` (fallback).
- **Search:** Tavily AI + arXiv/RSS feeds.
- **Database:** Neon PostgreSQL with `pgvector`.
- **Scheduling:** GitHub Actions (`workflow_dispatch`) triggered by `cron-job.org` in IST.
- **Publishing & Re-Auth:** LinkedIn Official Posts API (`POST /rest/posts`) + Telegram Bot expiry alerts + Render Free Tier FastAPI mobile OAuth callback.

Full Stage 0 report: [research_and_architecture.md](../../research_and_architecture.md).
