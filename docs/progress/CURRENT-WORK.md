# Current Work

- **Working On:** Milestone 6 — End-to-End Pipeline (`src/main.py`) & First Real-API Dry-Run
- **Why:** Connect M2 (Neon), M3 (Research + Dedup), M4 (Writer + Critic), and M5 (LinkedIn + Telegram) into one runnable command and test real post generation with live API keys.
- **Completed in Previous Milestone (M5):**
  - Installed `fastapi` and `uvicorn`.
  - Implemented `src/utils/telegram_notifier.py`, `src/publishing/linkedin_client.py`, `src/publishing/oauth_server.py`, and `tests/test_publishing.py`.
  - Verified `pytest -v` (`18 passed in 0.30s`).
- **Exact Current Task:** Push M5 to GitHub, create `src/main.py` and `tests/test_main_pipeline.py`, and run `python3 -m src.main --dry-run`.
- **Files to Create / Modify:**
  - `src/config.py` (add `oauth_base_url`), `.env.example`, `src/main.py`, `tests/test_main_pipeline.py`
- **Commands Executed (Last Verified):**
  - `pytest -v`: `18 passed in 0.30s`
- **Errors / Issues:** None.
- **Next Action:** Push M5, create M6 files, run `pytest -v`, then run `python3 -m src.main --dry-run` with real API keys in `.env`.
- **Do NOT Do Yet:** Do not configure GitHub Actions (`M7`) until `--dry-run` succeeds cleanly.
