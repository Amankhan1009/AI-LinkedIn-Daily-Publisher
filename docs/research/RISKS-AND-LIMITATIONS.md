# Risks and Limitations

1. **60-Day LinkedIn OAuth Expiration:** No refresh token on standard apps. Mitigated via 14/7/3/1-day Telegram Bot alerts + mobile Render OAuth callback.
2. **LinkedIn Spam Filters:** Repetitive or low-quality posts can throttle reach. Mitigated via 1 post/day cap, `pgvector` deduplication, and Critic verification.
3. **Free-Tier Policy/Quota Changes:** Mitigated via abstracted `LLMRouter` and `SearchRouter`.
4. **GitHub Actions Cron Delays:** Mitigated by triggering `workflow_dispatch` externally from `cron-job.org` in IST.
5. **Credential Exposure in Public Repo Logs:** Mitigated via `.gitignore`, GitHub Encrypted Secrets, Fernet DB encryption, and `SecretRedactingFilter`.
