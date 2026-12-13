# Milestone Tracker

| ID | Milestone Name | Objective | Status | Tasks | Dependencies | Verification | Completion Date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** | Foundation, Config & Security | Repo skeleton, `.gitignore`, `pyproject.toml`, `Settings`, Fernet & log redaction | **Completed** | 1. Config & `.env.example`<br>2. Security utilities<br>3. Unit tests & Git push | None | `pytest -v` (`3 passed in 0.11s`); pushed to `main` (`57f02f7`) | 2026-12-08 |
| **M2** | Neon DB & `pgvector` Schema | `README.md`, `psycopg` + `pgvector`, `schema.sql`, `connection.py`, `repository.py` | **Completed** | 1. Schema & indexes<br>2. Repository CRUD<br>3. Offline & Neon tests | M1 | `pytest -v` (`5 passed in 0.07s`); live Neon `Seeded 19 categories` | 2026-12-08 |
| **M3** | Research & Deduplication | Category selector, Tavily + arXiv/RSS clients, embedding deduplicator | **Completed** | 1. Category rotation<br>2. Search clients<br>3. `pgvector` dedup guard | M2 | `pytest -v` (`10 passed in 0.34s`) | 2026-12-08 |
| **M4** | Content & QC Gate | LLM router (Gemini + Groq `gpt-oss-120b`), 9 formats, deterministic + LLM Critic | **Completed** | 1. LLM router<br>2. Prompt templates<br>3. Deterministic + Critic gate | M3 | `pytest -v` (`14 passed in 0.24s`) | 2026-12-08 |
| **M5** | LinkedIn OAuth & Mobile Callback | LinkedIn Posts API client, Render FastAPI mobile OAuth service | **Completed** | 1. FastAPI OAuth server<br>2. Posts API client<br>3. Telegram notifier | M2 | `pytest -v` (`18 passed in 0.30s`) | 2026-12-08 |
| **M6** | E2E Pipeline & Telegram Alerts | `main.py` orchestrator, `tenacity` retries, Telegram 14/7/3/1-day alerts | **Completed** | 1. `main.py` orchestrator<br>2. Expiry alert check<br>3. Real-API `--dry-run` | M3, M4, M5 | `pytest -v` (`19 passed in 0.35s`) + live `--dry-run` | 2026-12-08 |
| **M7** | Mon/Wed/Fri IST Automation | GitHub Actions workflow, `render.yaml`, Render OAuth, Telegram, LinkedIn & `cron-job.org` | **In Progress** | 1. `daily_publish.yml` & `render.yaml`<br>2. Telegram/Render/LinkedIn setup<br>3. `cron-job.org` & live test | M6 | Pending | — |
| **M8** | Optional Streamlit Dashboard | Private Streamlit Cloud UI for post history & logs | **Pending** | 1. `dashboard/app.py`<br>2. Deploy to Streamlit Cloud<br>3. Verify live DB view | M2, M6 | — | — |
