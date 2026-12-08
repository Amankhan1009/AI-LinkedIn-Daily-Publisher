# Troubleshooting Guide

- **`ModuleNotFoundError: No module named 'src'`:** Run `pip install -e ".[dev]"` inside `.venv` and ensure `[tool.pytest.ini_options] pythonpath = ["."]` is in `pyproject.toml`.
- **`Failed to decrypt token`:** Verify `TOKEN_ENCRYPTION_KEY` in `.env` / GitHub Secrets matches the key used when the token was encrypted.
- **`401 Unauthorized` from LinkedIn:** Your 60-day OAuth access token expired. Tap the Telegram re-authentication link on your phone to mint a fresh token.
- **`429 RESOURCE_EXHAUSTED` (Gemini/Groq):** `LLMRouter` automatically falls back to the secondary provider with exponential backoff.
