# 08 — Technology Decisions

Summary of selected technologies (detailed trade-offs are recorded in [ARCHITECTURE-DECISIONS.md](decisions/ARCHITECTURE-DECISIONS.md)):

- **Language & Runtime:** Python 3.11+ (verified locally on Python 3.14.6).
- **Config & Validation:** `pydantic` + `pydantic-settings`.
- **Orchestration:** Deterministic Python + `PydanticAI`.
- **LLMs:** Google Gemini 2.5 Flash (primary) + Groq `openai/gpt-oss-120b` (fallback).
- **Search:** Tavily AI (1,000 credits/mo free) + arXiv/RSS.
- **Database:** Neon PostgreSQL + `pgvector` (`psycopg[binary]`).
- **Scheduling:** GitHub Actions (`workflow_dispatch`) triggered by `cron-job.org` in IST.
- **Mobile OAuth & Alerts:** Render Free Tier FastAPI service + Telegram Bot.
