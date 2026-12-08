# Current Work

- **Working On:** Milestone 4 — Content Generation & Quality Control Gate
- **Why:** Turn verified research sources into natural, human-like LinkedIn posts (using Gemini 2.5 Flash with Groq `openai/gpt-oss-120b` fallback) and block hallucinations, broken links, or AI clichés before publishing.
- **Completed in Previous Milestone (M3):**
  - Installed `httpx` and `google-genai`.
  - Implemented `models.py`, `category_selector.py`, `tavily_client.py`, `arxiv_client.py`, `deduplicator.py`, and `tests/test_research.py`.
  - Verified `pytest -v` (`10 passed in 0.34s`).
- **Exact Current Task:** Push M3 to GitHub, then create `src/generation/` and `tests/test_generation.py`.
- **Files to Create / Modify:**
  - `pyproject.toml` (add `groq`), `src/generation/__init__.py`, `src/generation/models.py`, `src/generation/llm_router.py`, `src/generation/prompts.py`, `src/generation/generator.py`, `src/generation/quality_gate.py`, `tests/test_generation.py`
- **Commands Executed (Last Verified):**
  - `pytest -v`: `10 passed in 0.34s`
- **Errors / Issues:** None.
- **Next Action:** Push M3, create M4 files, and run `pip install -e ".[dev]"` + `pytest -v`.
- **Do NOT Do Yet:** Do not start Milestone 5 (LinkedIn API & Mobile OAuth) until Milestone 4 tests pass.
