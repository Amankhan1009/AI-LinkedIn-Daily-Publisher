# Changelog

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
