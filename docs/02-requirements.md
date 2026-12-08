# 02 — Requirements

## Functional Requirements
- **FR-1:** Discover and rotate topics strictly within 19 AI categories.
- **FR-2:** Research live web/paper sources (never rely solely on LLM training memory).
- **FR-3:** Generate 1 original LinkedIn post/day across 9 rotating technical formats.
- **FR-4:** Reject duplicate topics/posts using `pgvector` cosine similarity (threshold `>= 0.82` over past 90 days).
- **FR-5:** Verify factual alignment against retrieved sources and validate cited URLs return HTTP 200.
- **FR-6:** Publish to personal LinkedIn profile via official Posts API (`POST /rest/posts`).
- **FR-7:** Run daily at a configurable **Indian Standard Time (IST)** schedule.
- **FR-8:** Notify user via **Telegram Bot** on pipeline failures and at **14, 7, 3, and 1 days** before the 60-day LinkedIn OAuth token expires.
- **FR-9:** Support mobile browser OAuth re-authentication without requiring a laptop.

## Non-Functional Requirements
- **NFR-1 (Cost):** Operate within `$0/month` free tiers (no credit card required).
- **NFR-2 (Security):** Encrypt OAuth tokens at rest (Fernet), never commit `.env`, and mask secrets in all logs.
- **NFR-3 (Compliance):** Strictly no browser automation, scraping, cookie theft, or automated engagement (likes/comments/DMs).
