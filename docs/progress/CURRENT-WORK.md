# Current Work

- **Working On:** Milestone 7 — Mon/Wed/Fri IST Automation, Render Mobile OAuth & Live Setup
- **Why:** Automate the verified pipeline 3 days/week (Mon/Wed/Fri in IST) at `$0/month` and deploy the mobile OAuth callback server + Telegram alerts.
- **Exact Current Task:** Add `.github/workflows/daily_publish.yml`, `render.yaml`, and the Mon/Wed/Fri IST weekday guard in `src/main.py`.
- **Files to Create / Modify:**
  - `.github/workflows/daily_publish.yml`
  - `render.yaml`
  - `src/main.py` (IST Mon/Wed/Fri guard + `--force` flag)
- **Next Action:** User creates files, runs `pytest -v`, pushes to `main`, and then we configure Telegram, Render, LinkedIn, and `cron-job.org`.
