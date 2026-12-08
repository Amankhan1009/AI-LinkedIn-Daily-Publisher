# Current Work

- **Working On:** Milestone 5 — LinkedIn Posts API & Mobile OAuth Service (Render Free Tier)
- **Why:** Enable official LinkedIn publishing (`POST /rest/posts`), Telegram Bot notifications, and one-tap mobile browser OAuth re-authentication every 60 days without needing a laptop.
- **Completed in Previous Milestone (M4):**
  - Installed `groq` SDK.
  - Renamed `models.py` to `schemas.py` across `src/research/` and `src/generation/`.
  - Implemented `llm_router.py` (Gemini 2.5 Flash + Groq `openai/gpt-oss-120b`), `prompts.py`, `generator.py`, `quality_gate.py`, and `tests/test_generation.py`.
  - Verified `pytest -v` (`14 passed in 0.24s`).
- **Exact Current Task:** Push M4 to GitHub, then create `src/publishing/` and `src/utils/telegram_notifier.py`.
- **Files to Create / Modify:**
  - `pyproject.toml` (add `fastapi`, `uvicorn`), `src/publishing/__init__.py`, `src/publishing/linkedin_client.py`, `src/publishing/oauth_server.py`, `src/utils/telegram_notifier.py`, `tests/test_publishing.py`
- **Commands Executed (Last Verified):**
  - `pytest -v`: `14 passed in 0.24s`
- **Errors / Issues:** None.
- **Next Action:** Push M4, create M5 files, and run `pip install -e ".[dev]"` + `pytest -v`.
- **Do NOT Do Yet:** Do not start Milestone 6 (`main.py` orchestrator) until Milestone 5 tests pass.
