# Pending Tasks

## High Priority
- **M3:** Build Research & Deduplication Pipeline (Tavily, arXiv, `pgvector` similarity guard) (Depends on: M2 — Completed).
- **M4:** Build Content Generation & Quality Gate (Gemini 2.5 Flash + Groq `openai/gpt-oss-120b`, Critic) (Depends on: M3).
- **M5:** Build LinkedIn Posts API Client & Render FastAPI Mobile OAuth Service (Depends on: M2 — Completed).
- **M6:** Build E2E `main.py` Orchestrator & Telegram Bot Alerts (Depends on: M3, M4, M5).

## Medium Priority
- **M7:** Configure GitHub Actions (`daily_publish.yml`) + `cron-job.org` IST schedule (Depends on: M6).

## Low Priority
- **M8:** Build & deploy optional Streamlit Dashboard (`dashboard/app.py`) (Depends on: M2, M6).
