# LinkedIn API Research

## Key Verified Findings
- **Self-Serve Product:** **Share on LinkedIn** grants `w_member_social` without partner approval. **OpenID Connect** (`openid`, `profile`) provides `urn:li:person:{id}` via `GET /v2/userinfo`.
- **Endpoint:** `POST https://api.linkedin.com/rest/posts` with `Linkedin-Version: YYYYMM` and `X-Restli-Protocol-Version: 2.0.0`.
- **Native Scheduling:** Not supported (`PUBLISHED` posts go live immediately).
- **60-Day Token Limit:** Standard apps receive a 60-day access token (`expires_in: 5184000`s) with **no programmatic refresh token**.
- **Mobile Solution:** Telegram alerts at 14/7/3/1 days + Render Free Tier FastAPI `/auth/linkedin/login` & `/auth/linkedin/callback` for one-tap phone re-authentication.
- **Compliance (User Agreement §8.2):** Direct API publishing is permitted; automated liking/commenting/DMing, scraping, and browser automation are strictly prohibited.
