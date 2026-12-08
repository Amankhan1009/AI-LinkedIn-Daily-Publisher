# 09 — Security Design

## Secret Management
- **Local:** Stored in `.env` (explicitly excluded by `.gitignore`).
- **CI/CD:** Stored in GitHub Actions Encrypted Secrets.
- **Render OAuth Service:** Stored in Render Environment Variables.

## Token Encryption at Rest
- LinkedIn OAuth access tokens are encrypted before database insertion using **Fernet symmetric encryption** (`cryptography.fernet.Fernet`) with `TOKEN_ENCRYPTION_KEY`.
- Decryption occurs in memory only when executing `POST /rest/posts`.

## Log Redaction
- `SecretRedactingFilter` in `src/utils/security.py` intercepts all log records and masks known secret strings and `Authorization: Bearer ...` headers with `***REDACTED***`.

## Mobile OAuth Endpoint Protection
- `/auth/linkedin/login` requires a shared `OAUTH_LOGIN_SECRET` query parameter so unauthorized visitors cannot initiate OAuth flows.
- `/auth/linkedin/callback` validates an HMAC-signed `state` parameter to prevent CSRF attacks.
