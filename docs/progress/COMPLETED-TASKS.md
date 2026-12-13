# Completed Tasks

## 2026-12-13 — Milestone 8 Verified (Streamlit Monitoring Dashboard)
- **M8-T1 (Dashboard UI):** Created `dashboard/app.py` and `dashboard/requirements.txt` with KPI metrics, Post History viewer, AI Category Coverage table, and Pipeline Run Logs.
- **M8-T2 (Env & Secrets Fallback):** Updated `get_dsn()` to read `os.getenv("DATABASE_URL")` first with `try/except` fallback to `st.secrets` for both local `.env` and Streamlit Community Cloud.
- **M8-T3 (Verification):** Verified live against Neon PostgreSQL on `http://localhost:8501`.

## 2026-12-08 — Milestone 6 Verified (Live Dry-Run)
- **M6-T1 (Orchestrator):** Built `src/main.py` and `tests/test_main_pipeline.py`.
- **M6-T2 (API Model Updates):** Updated to `gemini-embedding-001` and `gemini-3.5-flash-lite`; excluded low-signal domains in Tavily.
- **M6-T3 (Verification):** `pytest -v` (`19 passed in 0.35s`) and live `python3 -m src.main --dry-run` generated and saved a verified Transformer Attention post to Neon.

## 2026-12-13 — Milestone 7 Verified (Production Live)
- **M7-T1 (Automation & Hosting):** Added `.github/workflows/daily_publish.yml` (Mon/Wed/Fri 09:00 IST), `render.yaml`, and Mon/Wed/Fri IST weekday guard in `src/main.py`.
- **M7-T2 (Integrations):** Deployed Render service, connected Telegram Bot (`@linkedai_daily_aman_bot`), connected `AI Engineering Digest` Page via `BufferPublisher`, and added Cloudflare `Leonardo Lucid Origin` + `Pillow` banners + `Frontier AI Model Releases` official lab search.
- **M7-T3 (Verification):** `pytest -v` (`21 passed`) and GitHub Actions workflow `#1` succeeded in 35s.

## 2026-12-13 — Milestone 6 Verified
- **M6-T1 (Orchestrator):** Built `src/main.py` and `tests/test_main_pipeline.py`.
- **M6-T2 (Anti-Hallucination & Voice):** Added cross-model Critic (`Gemini` ↔ `Groq`), single-source grounding, `1,100–1,200` char excerpts, and scannable LinkedIn formatting.
- **M6-T3 (Verification & Images):** Added `ArticleImageFetcher` (`og:image` extractor + LinkedIn `/rest/images` upload); `pytest -v` (`20 passed in 0.23s`) and live `--dry-run` on `LLM Security` passed on first try.

## 2026-12-08 — Milestone 5 Verified
- **M5-T1 (Telegram Notifier):** Built `src/utils/telegram_notifier.py` for expiry warnings and failure alerts.
- **M5-T2 (LinkedIn & Mobile OAuth):** Built `src/publishing/linkedin_client.py` (`/rest/posts`) and `src/publishing/oauth_server.py` (FastAPI with HMAC `state`).
- **M5-T3 (Verification):** Installed `fastapi` and `uvicorn`; ran `pytest -v` (`18 passed in 0.30s`).

## 2026-12-08 — Milestone 4 Verified
- **M4-T1 (LLM Router):** Built `llm_router.py` with Gemini 2.5 Flash primary and Groq `openai/gpt-oss-120b` fallback.
- **M4-T2 (Generation & QC):** Built `prompts.py`, `generator.py`, and `quality_gate.py` (deterministic + Critic gate).
- **M4-T3 (Refactor & Verification):** Renamed `models.py` → `schemas.py`; installed `groq`; ran `pytest -v` (`14 passed in 0.24s`).

## 2026-12-08 — Milestone 3 Verified
- **M3-T1 (Research Clients):** Built `category_selector.py`, `tavily_client.py`, and `arxiv_client.py`.
- **M3-T2 (Semantic Deduplication):** Built `deduplicator.py` using Gemini `text-embedding-004` + Neon `pgvector`.
- **M3-T3 (Verification):** Installed `httpx` and `google-genai`; ran `pytest -v` (`10 passed in 0.34s`).

## 2026-12-08 — Milestone 2 Verified & Seeded
- **M2-T1 (Schema & Packaging):** Created `README.md`, updated `pyproject.toml` with `psycopg[binary]` and `pgvector`, and wrote `src/db/schema.sql`, `connection.py`, `repository.py`.
- **M2-T2 (Offline Tests):** Ran `pytest -v` (`5 passed in 0.07s`).
- **M2-T3 (Live Neon DB):** Applied `schema.sql` (`pgvector` + 6 tables + HNSW indexes) and seeded 19 AI categories (`Seeded 19 categories`).
- **Docs Sync:** Added structured `docs/` suite and pushed `README.md` + `docs/` to `main` (`f6cec61`).

## 2026-12-08 — Stage 0 & Milestone 1
- **Stage 0 Research Completed:** Verified LinkedIn Posts API, 60-day OAuth token constraint, Buffer GraphQL alternative, Gemini/Groq/OpenRouter free tiers, Tavily/Exa/SerpAPI, Neon vs Supabase, and GitHub Actions + `cron-job.org` scheduling.
- **M1-T1 (Foundation & Config):** Created `.gitignore`, `.env.example`, `pyproject.toml`, `src/config.py`.
- **M1-T2 (Security Utilities):** Implemented Fernet encryption (`encrypt_token`, `decrypt_token`) and `SecretRedactingFilter` in `src/utils/security.py`.
- **M1-T3 (Verification & Git Push):** Ran `pytest -v` (`3 passed in 0.11s` on Python 3.14.6) and pushed commit `57f02f7` to `https://github.com/Amankhan1009/AI-LinkedIn-Daily-Publisher`.
