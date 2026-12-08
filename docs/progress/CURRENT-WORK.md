# Current Work

- **Working On:** Milestone 3 — Research & Deduplication Pipeline
- **Why:** Enable grounded, fresh AI topic discovery using Tavily Search + arXiv API, and prevent duplicate topics using Gemini embeddings (`text-embedding-004`) + Neon `pgvector` cosine similarity.
- **Completed in Previous Milestone (M2):**
  - Installed `psycopg[binary]` and `pgvector`.
  - Verified `pytest -v` (`5 passed in 0.07s`).
  - Applied `schema.sql` and seeded 19 AI categories in live Neon PostgreSQL.
- **Exact Current Task:** Create `src/research/` modules (`category_selector.py`, `tavily_client.py`, `arxiv_client.py`, `deduplicator.py`) and `tests/test_research.py`.
- **Files to Create / Modify:**
  - `pyproject.toml` (add `httpx`, `google-genai`), `src/research/__init__.py`, `src/research/category_selector.py`, `src/research/tavily_client.py`, `src/research/arxiv_client.py`, `src/research/deduplicator.py`, `tests/test_research.py`
- **Commands Executed (Last Verified):**
  - `pytest -v`: `5 passed in 0.07s`
  - Neon DB init: `Seeded 19 categories`
  - `git push origin main`: `f6cec61` (`README.md` + `docs/`)
- **Errors / Issues:** None.
- **Next Action:** Push M2 code (`pyproject.toml`, `src/db/`, `tests/test_db_repository.py`, updated `docs/`), then build and test Milestone 3.
- **Do NOT Do Yet:** Do not start Milestone 4 (LLM Content Generation) until Milestone 3 tests pass.
