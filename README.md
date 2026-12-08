# AI LinkedIn Daily Publisher

An autonomous, production-grade AI publishing system that discovers Artificial Intelligence developments, researches credible sources, generates original human-like LinkedIn posts, verifies factual accuracy and originality, and publishes one post daily to a personal LinkedIn profile at **\$0/month**.

## Key Features
- **AI-Only Topic Rotation:** Covers 19 AI sub-domains across 5 pillars with cooldown tracking so topics never feel repetitive.
- **Grounded Research:** Combines **Tavily AI** search with **arXiv API** & RSS feeds—never relying solely on LLM memory.
- **Semantic Deduplication:** Uses 768-dimensional embeddings stored in **Neon PostgreSQL (`pgvector`)** to reject duplicate topics from the past 90 days.
- **Human-Like Content & Quality Gate:** Rotates across 9 technical formats, enforces anti-AI-slop rules, validates cited URLs (`HTTP 200`), and runs an independent LLM Critic pass.
- **Compliant Direct Publishing:** Publishes via LinkedIn's official `POST /rest/posts` API (`w_member_social`).
- **Mobile-Friendly 60-Day OAuth & Telegram Alerts:** Sends automated **Telegram Bot** reminders before the 60-day LinkedIn token expires, with a one-tap link to a **Render Free Tier FastAPI** callback for phone-based re-authentication.

## Tech Stack
- **Language & Orchestration:** Python 3.11+, PydanticAI, Pydantic Settings
- **LLMs:** Google Gemini 2.5 Flash (primary) + Groq `openai/gpt-oss-120b` (fallback)
- **Research:** Tavily AI, arXiv API, RSS
- **Database:** Neon PostgreSQL + `pgvector` (`psycopg[binary]`)
- **Scheduling:** GitHub Actions (`workflow_dispatch`) + `cron-job.org` (IST)
- **Notifications & Mobile OAuth:** Telegram Bot API + FastAPI (Render Free Tier)

## Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
pytest -v
```

## Documentation
All architecture, setup, research, decisions, and live progress tracking live in [`docs/`](docs/README.md):
- [Project Overview](docs/01-project-overview.md) · [System Architecture](docs/03-system-architecture.md) · [Database Design](docs/06-database-design.md)
- [Setup Guide](docs/development/SETUP-GUIDE.md) · [Testing Guide](docs/development/TESTING-GUIDE.md)
- [Project Status](docs/progress/PROJECT-STATUS.md) · [Milestone Tracker](docs/progress/MILESTONE-TRACKER.md) · [Roadmap Checklist](docs/progress/ROADMAP-CHECKLIST.md)
