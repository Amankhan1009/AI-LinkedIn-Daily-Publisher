# Changelog

## [2026-12-27] — Original Editorial Blueprint Infographics & Writer Polish
- **Changed:** Added `src/publishing/infographic_generator.py` (`InfographicSpec` + original HTML/CSS + SVG template + 4 pillar accent palettes + Playwright Chromium / local Chrome `2×` Retina renderer), wired as primary non-release visual in `src/main.py`, tightened anti-overclaim grounding rules & mobile font sizes, sharpened `WRITER_SYSTEM_PROMPT`, added optional `[infographic]` extra in `pyproject.toml`, added Playwright Chromium install to `.github/workflows/daily_publish.yml`, and added HTML-escaping/branding unit test (`22 passed`).
- **Why:** Replace generic abstract AI artwork with original, grounded, save-worthy editorial blueprint infographics branded to `AI Engineering Digest • Curated by Md Aman Alam` while keeping the Docker image slim.
- **Files Affected:** `src/publishing/infographic_generator.py`, `src/main.py`, `src/generation/prompts.py`, `pyproject.toml`, `.github/workflows/daily_publish.yml`, `tests/test_publishing.py`, `README.md`, `docs/*`

## [2026-12-20] — Exact Scheduling, Trusted Domains & Docker CI/CD
- **Changed:** Switched scheduling exclusively to `cron-job.org` (`workflow_dispatch` at 09:00 AM IST Mon/Wed/Fri), removed duplicate GitHub `schedule:` cron, restored `20 hours` publish cooldown, added `TRUSTED_AI_DOMAINS` allowlist, added `flux-1-schnell` + Unicode punctuation fixes + Telegram live publish alert with link, added `.dockerignore`, multi-stage non-root `Dockerfile`, and `.github/workflows/docker_ci.yml` pushing `:latest` + SHA tags to Docker Hub, and recorded live Streamlit URL (`https://ai-linkedin-daily-publisher.streamlit.app`).
- **Why:** Eliminate 16-hour GitHub cron delays and duplicate same-day posts, enforce authoritative sources, add DevSecOps container CI, and improve observability.
- **Files Affected:** `.github/workflows/daily_publish.yml`, `.github/workflows/docker_ci.yml`, `Dockerfile`, `.dockerignore`, `src/main.py`, `src/publishing/ai_image_generator.py`, `src/publishing/card_generator.py`, `README.md`, `docs/*`

## [2026-12-13] — Milestone 8 Verified (Streamlit Dashboard)
- **Changed:** Added `dashboard/app.py` and `dashboard/requirements.txt`; verified live against Neon PostgreSQL on `http://localhost:8501`.
- **Why:** Provide a visual monitoring UI for post history, Critic scores, AI category rotation, and pipeline run logs.
- **Files Affected:** `dashboard/app.py`, `dashboard/requirements.txt`, `docs/progress/*`

## [2026-12-08] — Milestone 6 Verified
- **Changed:** Added `src/main.py` and `tests/test_main_pipeline.py`; updated Gemini models to `gemini-embedding-001` & `gemini-3.5-flash-lite`; verified `19 passed in 0.35s` and live `--dry-run`.
- **Why:** Complete end-to-end pipeline and validate real API integration before scheduling automation.
- **Files Affected:** `src/config.py`, `.env.example`, `src/main.py`, `src/research/*`, `src/generation/*`, `tests/test_main_pipeline.py`, `docs/progress/*`

## [2026-12-13] — Milestone 7 Verified & Live
- **Changed:** Deployed Render service, added `BufferPublisher`, `CloudflareImageGenerator` (`@cf/leonardo/lucid-origin`), `Frontier AI Model Releases` official lab search, and verified GitHub Actions workflow `#1` (`35s`).
- **Why:** Automate Mon/Wed/Fri IST publishing to separate `AI Engineering Digest` LinkedIn Page at `$0/month`.
- **Files Affected:** `.github/workflows/daily_publish.yml`, `render.yaml`, `src/main.py`, `src/config.py`, `src/db/*`, `src/publishing/*`, `src/research/tavily_client.py`, `tests/*`, `docs/progress/*`

## [2026-12-13] — Milestone 6 Verified
- **Changed:** Completed `src/main.py`, cross-model Critic, Groq JSON recovery, single-source grounding, and `ArticleImageFetcher` (`og:image`); verified `20 passed in 0.23s` and clean live `--dry-run`.
- **Why:** Ensure zero unsupported claims and consistent scannable LinkedIn quality before automation.
- **Files Affected:** `src/config.py`, `.env.example`, `src/main.py`, `src/generation/*`, `src/research/tavily_client.py`, `tests/test_main_pipeline.py`, `docs/progress/*`

## [2026-12-08] — Milestone 5 Verified
- **Changed:** Added `src/publishing/*`, `src/utils/telegram_notifier.py`, and `tests/test_publishing.py`; verified `18 passed in 0.30s`.
- **Why:** Complete official LinkedIn publishing, Telegram alerts, and mobile-friendly OAuth renewal.
- **Files Affected:** `pyproject.toml`, `src/publishing/*`, `src/utils/telegram_notifier.py`, `tests/test_publishing.py`, `docs/progress/*`

## [2026-12-08] — Milestone 4 Verified
- **Changed:** Added `src/generation/` modules, `tests/test_generation.py`, and renamed `models.py` to `schemas.py`; verified `14 passed in 0.24s`.
- **Why:** Complete AI post writing, Groq fallback, and quality/fact-check gate.
- **Files Affected:** `pyproject.toml`, `src/research/schemas.py`, `src/generation/*`, `tests/test_generation.py`, `docs/progress/*`

## [2026-12-08] — Milestone 3 Verified
- **Changed:** Added `src/research/` modules and `tests/test_research.py`; verified `10 passed in 0.34s`; updated `docs/progress/`.
- **Why:** Complete live AI research and `pgvector` duplicate detection before content generation.
- **Files Affected:** `pyproject.toml`, `src/research/*`, `tests/test_research.py`, `docs/progress/*`

## [2026-12-08] — Milestone 2 Verified & Neon Seeded
- **Changed:** Verified M2 `pytest -v` (`5 passed`), applied `schema.sql` to Neon PostgreSQL, seeded 19 AI categories, and updated `docs/progress/`.
- **Why:** Complete database persistence layer before building research & deduplication.
- **Files Affected:** `docs/progress/*`

## [2026-12-08] — Documentation System & M2 Preparation
- **Changed:** Created structured `docs/` directory covering architecture, progress, development guides, decisions, and research.
- **Why:** Enforce synchronized documentation and session recovery per project governance rules.
- **Files Affected:** `docs/**`

## [2026-12-08] — Milestone 1 Completed & Pushed
- **Changed:** Initialized Python 3.14 virtual environment, `pyproject.toml`, `src/config.py`, `src/utils/security.py`, `tests/test_security.py`; pushed to `main` (`57f02f7`).
- **Why:** Establish secret hygiene, Fernet token encryption, and typed configuration before database/API work.
- **Architectural Impact:** Confirmed `openai/gpt-oss-120b` as Groq fallback, Telegram Bot for alerts, and Render Free Tier FastAPI for mobile OAuth.
