<div align="center">

# AI LinkedIn Daily Publisher (`AI Engineering Digest`)

**An autonomous, production-grade AI research, verification, visual infographic generation, and LinkedIn publishing pipeline — running 3x/week (Mon/Wed/Fri at 09:00 AM IST) at \$0/month.**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-22%20Passing-2EA44F?logo=pytest&logoColor=white)](tests/)
[![PostgreSQL pgvector](https://img.shields.io/badge/Neon-pgvector%20768d-00E599?logo=postgresql&logoColor=black)](src/db/schema.sql)
[![CI/CD](https://img.shields.io/badge/GitHub%20Actions-Mon%2FWed%2FFri%20IST-2088FF?logo=github-actions&logoColor=white)](.github/workflows/daily_publish.yml)
[![Docker CI](https://img.shields.io/badge/Docker%20CI-Docker%20Hub-2496ED?logo=docker&logoColor=white)](.github/workflows/docker_ci.yml)
[![Cost](https://img.shields.io/badge/Monthly%20Cost-%240%2Fmonth-brightgreen)](#-tech-stack-0month)
[![LinkedIn Page](https://img.shields.io/badge/LinkedIn-AI%20Engineering%20Digest-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/company/linkedai-daily/)

**Live Page:** [AI Engineering Digest on LinkedIn](https://www.linkedin.com/company/linkedai-daily/) · **Live Dashboard:** [Streamlit App](https://ai-linkedin-daily-publisher.streamlit.app) · **Built by:** [Md Aman Alam](https://www.linkedin.com/in/md-aman-alam-a04552289/)

</div>

---

## Overview

**AI Engineering Digest** eliminates manual content curation and generic "AI slop" by running an end-to-end, grounded publishing workflow in the cloud:

1. **Discovers** fresh AI engineering news, official lab releases (OpenAI, Anthropic, Google DeepMind, DeepSeek, Qwen, Mistral, xAI), and arXiv papers — strictly restricted to a curated `TRUSTED_AI_DOMAINS` allowlist.
2. **Remembers** every past post using **768-dimensional vector embeddings** in **Neon PostgreSQL (`pgvector`)** so topics never repeat.
3. **Writes & Cross-Checks** scannable LinkedIn posts using **Gemini 3.5 Flash-Lite** and an independent **Cross-Model Critic** (**Groq `openai/gpt-oss-120b`**) with live HTTP URL verification and automatic revision loops.
4. **Generates Original Blueprint Infographics** (`1080 × 1350` at `2×` Retina) via **HTML/CSS + SVG + Playwright Chromium** (with pillar-specific accent palettes and strict anti-overclaim grounding), falling back to **Cloudflare Workers AI (`@cf/leonardo/lucid-origin` → `@cf/black-forest-labs/flux-1-schnell`)** or **Pillow** takeaway cards — served via **Neon `BYTEA` + FastAPI on Render**.
5. **Publishes, Containerizes & Alerts** automatically to the **AI Engineering Digest** LinkedIn Page via **Buffer GraphQL**, builds & pushes a multi-stage **non-root Docker image** to Docker Hub via **Docker CI**, sends instant **Telegram** notifications with the live post link, and visualizes metrics in a live **Streamlit** dashboard.

---

## System Architecture

```mermaid
flowchart LR
    A["cron-job.org<br/>(Mon/Wed/Fri 09:00 IST)"] --> B["GitHub Actions<br/>1. pytest -v (22 Tests)"]
    B --> C["2. Research<br/>Tavily Allowlist + arXiv"]
    C --> D["3. pgvector Dedup<br/>(gemini-embedding-001)"]
    D --> E["4. Writer LLM<br/>(Gemini / Groq)"]
    E --> F["5. Cross-Model Critic<br/>+ URL Check"]
    F -->|Revise up to 2x| E
    F -->|Approved| G["6. Infographic Pipeline<br/>HTML/CSS + Playwright PNG"]
    G --> H["7. Neon BYTEA +<br/>Render /cards/*.png"]
    H --> I["8. Buffer GraphQL<br/>LinkedIn Page"]
    I --> J["9. Telegram Alert<br/>+ Streamlit Dashboard"]
```

---

## Key Features

- **20 AI Categories × 9 Formats:** Rotates across 20 curated AI domains (from *Frontier AI Model Releases* and *Agentic AI* to *LLM Security* and *MCP*) with per-category cooldowns (`5–10` days) and 9 technical post formats.
- **Trusted Sources & Paper Grounding:** Restricts all Tavily searches to `TRUSTED_AI_DOMAINS` (official AI labs, universities, and major engineering publications) and parses **arXiv Atom XML** for research papers.
- **Semantic Deduplication (`pgvector`):** Embeds topics and posts via `gemini-embedding-001` (768-dim) and queries Neon's HNSW cosine index (`vector_cosine_ops`) to prevent duplicate coverage.
- **Anti-Hallucination Cross-Model Critic:** Enforces deterministic checks (`300–2,800` chars, zero banned clichés, live `HTTP 200` source verification) followed by an independent Critic model (`Gemini` ↔ `Groq`) that never grades its own output.
- **Original Editorial Blueprint Infographics:** Converts each approved post into a grounded `InfographicSpec` JSON and renders a crisp `1080 × 1350` (`2×` Retina) HTML/CSS + SVG blueprint (masthead, `FIG 01` topology diagram, 4-step lifecycle, Before vs. After matrix, 3-column playbook, key takeaway) using Playwright Chromium — with `og:image` (model releases only), **Cloudflare `@cf/leonardo/lucid-origin` → `flux-1-schnell`**, and `TakeawayCardGenerator` fallbacks.
- **Exact Scheduling & Double-Post Protection:** `cron-job.org` fires `workflow_dispatch` at **09:00 AM IST sharp** (Mon/Wed/Fri) with a **20-hour Postgres cooldown** preventing duplicate same-day posts.
- **DevSecOps Docker CI:** Separate `.github/workflows/docker_ci.yml` runs `pytest -v`, builds a multi-stage **non-root** `python:3.12-slim` image, and pushes `:latest` + `:<commit-sha>` tags to Docker Hub on pushes to `main`.
- **Telegram Alerts & Live Streamlit Dashboard:** Sends instant Telegram alerts on publish (with live link), failures, or expiry, and monitors everything at [ai-linkedin-daily-publisher.streamlit.app](https://ai-linkedin-daily-publisher.streamlit.app).

---

## Tech Stack (\$0/month)

| Layer | Technology |
| :--- | :--- |
| **Core & Validation** | Python 3.12+, Pydantic v2, Pydantic Settings, `httpx` |
| **Database & Vectors** | Neon Serverless PostgreSQL + `pgvector` (`psycopg[binary]`) |
| **LLMs & Embeddings** | Google Gemini (`gemini-3.5-flash-lite`, `gemini-embedding-001`) + Groq (`openai/gpt-oss-120b`) |
| **Research** | Tavily Search API (`TRUSTED_AI_DOMAINS`) + arXiv Atom API |
| **Visuals** | HTML/CSS + SVG + Playwright Chromium (`2×` Retina), Cloudflare Workers AI (`lucid-origin` → `flux-1-schnell`), Pillow |
| **Publishing & OAuth** | Buffer GraphQL API (`BufferPublisher`), LinkedIn `/rest/posts`, FastAPI on Render |
| **Scheduling & CI/CD** | `cron-job.org` + GitHub Actions (`daily_publish.yml` + `docker_ci.yml`), Docker Hub |
| **Dashboard & Security** | Streamlit Community Cloud, Fernet (`cryptography`) token encryption, `SecretRedactingFilter`, non-root Docker |

---

## Quick Start

### 1. Setup & Run Tests
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # Fill in your API keys & DATABASE_URL
pytest -v
```

### 2. Run a Safe Dry-Run (No LinkedIn Publish)
```bash
python -m src.main --dry-run --trigger cli
```
*(Locally on macOS, `InfographicGenerator` automatically uses installed Google Chrome if Playwright isn't installed.)*

### 3. Launch the Monitoring Dashboard
```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

---

## Project Structure

```text
├── .github/workflows/
│   ├── daily_publish.yml                 # 3-job Mon/Wed/Fri IST publish workflow (Playwright Chromium)
│   └── docker_ci.yml                     # Test → build & push multi-stage Docker image to Docker Hub
├── dashboard/                            # Live Streamlit monitoring dashboard
├── docs/                                 # Architecture, decisions, progress & interview guide
├── src/
│   ├── config.py                         # Typed environment settings
│   ├── main.py                           # End-to-end pipeline orchestrator & CLI
│   ├── db/                               # Neon schema.sql (7 tables), connection & repository
│   ├── research/                         # Category rotation, Tavily, arXiv & pgvector dedup
│   ├── generation/                       # LLMRouter (Gemini/Groq), prompts & Cross-Model Critic
│   ├── publishing/                       # InfographicGenerator, Cloudflare/Pillow, Buffer, LinkedIn & FastAPI
│   └── utils/                            # Fernet security, log redaction & Telegram alerts
├── tests/                                # 22 offline unit tests
├── Dockerfile                            # Multi-stage non-root python:3.12-slim image
├── .dockerignore                         # Blocks .env, .git, .venv, docs & caches from image
├── pyproject.toml                        # Dependencies & optional [infographic] Playwright extra
└── render.yaml                           # Render web service configuration
```

---

## Documentation

- [**Complete Project Explanation & Interview Guide**](docs/PROJECT-EXPLANATION-AND-INTERVIEW-GUIDE.md) *(Start-to-finish walkthrough in simple + technical terms)*
- [System Architecture](docs/03-system-architecture.md) · [Database Design](docs/06-database-design.md) · [Architecture Decisions](docs/decisions/ARCHITECTURE-DECISIONS.md)
- [Setup Guide](docs/development/SETUP-GUIDE.md) · [Testing Guide](docs/development/TESTING-GUIDE.md)
- [Project Status](docs/progress/PROJECT-STATUS.md) · [Milestone Tracker](docs/progress/MILESTONE-TRACKER.md) · [Changelog](docs/progress/CHANGELOG.md)
