# Deployment Guide

*(Will be finalized in Milestones 5, 7, and 8.)*

## Planned Deployment Targets (`$0/month`)
1. **Daily Pipeline:** GitHub Actions (`.github/workflows/daily_publish.yml`) triggered via `workflow_dispatch` from `cron-job.org` at configured IST time.
2. **Database:** Neon PostgreSQL Free Tier (`neon.tech`).
3. **Mobile OAuth Service:** Render Free Tier Web Service hosting FastAPI `/auth/linkedin/login` and `/auth/linkedin/callback`.
4. **Optional Dashboard:** Streamlit Community Cloud (1 private repo free).
