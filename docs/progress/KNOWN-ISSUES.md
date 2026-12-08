# Known Issues & Limitations

| ID | Issue / Limitation | Severity | Status | Mitigation / Workaround |
| :--- | :--- | :--- | :--- | :--- |
| **KI-1** | LinkedIn standard developer apps issue 60-day access tokens with **no programmatic refresh token**. | High | Active (Architectural) | Telegram Bot alerts at 14, 7, 3, and 1 days + mobile-friendly Render FastAPI OAuth callback. |
| **KI-2** | Groq `Llama 3.3 70B` is deprecated. | Medium | Resolved | Switched fallback model to `openai/gpt-oss-120b`. |
| **KI-3** | Groq free tier has tight TPM limits (8K–15K TPM). | Low | Active (Monitored) | Keep retrieved source excerpts concise (~1,500–3,000 tokens per prompt). |
| **KI-4** | `setuptools` warned `README.md cannot be found` during M1 editable install. | Low | **Resolved** | Created `README.md` in M2; `pip install -e ".[dev]"` now runs with zero warnings. |
