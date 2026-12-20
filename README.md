<div align="center">

# AI LinkedIn Daily Publisher (`AI Engineering Digest`)

**An autonomous, production-grade AI research, verification, visual generation, and LinkedIn publishing pipeline — running 3x/week (Mon/Wed/Fri at 09:00 AM IST) at \$0/month.**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-21%20Passing-2EA44F?logo=pytest&logoColor=white)](tests/)
[![PostgreSQL pgvector](https://img.shields.io/badge/Neon-pgvector%20768d-00E599?logo=postgresql&logoColor=black)](src/db/schema.sql)
[![CI/CD](https://img.shields.io/badge/GitHub%20Actions-Mon%2FWed%2FFri%20IST-2088FF?logo=github-actions&logoColor=white)](.github/workflows/daily_publish.yml)
[![Cost](https://img.shields.io/badge/Monthly%20Cost-%240%2Fmonth-brightgreen)](#-tech-stack-0month)
[![LinkedIn Page](https://img.shields.io/badge/LinkedIn-AI%20Engineering%20Digest-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/company/145603966/)

**Live Page:** [AI Engineering Digest on LinkedIn](https://www.linkedin.com/company/145603966/) · **Live Dashboard:** [Streamlit App](https://ai-linkedin-daily-publisher.streamlit.app) · **Built by:** [Md Aman Alam](https://www.linkedin.com/in/md-aman-alam-a04552289/)

</div>

---

## Overview

**AI Engineering Digest** eliminates manual content curation and generic "AI slop" by running an end-to-end, grounded publishing workflow in the cloud:

1. **Discovers** fresh AI engineering news, official lab releases (OpenAI, Anthropic, Google DeepMind, DeepSeek, Qwen, Mistral, xAI), and arXiv papers.
2. **Remembers** every past post using **768-dimensional vector embeddings** in **Neon PostgreSQL (`pgvector`)** so topics never repeat.
3. **Writes & Cross-Checks** scannable LinkedIn posts using **Gemini 3.5 Flash-Lite** and an independent **Cross-Model Critic** (**Groq `openai/gpt-oss-120b`**) with live HTTP URL verification and automatic revision loops.
4. **Illustrates** every post using real in-article charts (`og:image`), **Cloudflare Workers AI (`@cf/leonardo/lucid-origin`)** editorial art, or **Pillow** takeaway cards served via **FastAPI on Render**.
5. **Publishes & Alerts** automatically to the **AI Engineering Digest** LinkedIn Page via **Buffer GraphQL**, sends instant **Telegram** notifications with the live post link, and visualizes metrics in a **Streamlit** dashboard.

---

## System Architecture

```mermaid
flowchart LR
    A["GitHub Actions<br/>(Mon/Wed/Fri 09:00 IST)"] --> B["1. pytest -v<br/>(21 Tests)"]
    B --> C["2. Research<br/>Tavily + arXiv"]
    C --> D["3. pgvector Dedup<br/>(gemini-embedding-001)"]
    D --> E["4. Writer LLM<br/>(Gemini / Groq)"]
    E --> F["5. Cross-Model Critic<br/>+ URL Check"]
    F -->|Revise up to 2x| E
    F -->|Approved| G["6. Image Pipeline<br/>og:image / Lucid Origin / Pillow"]
    G --> H["7. Neon BYTEA +<br/>Render /cards/*.png"]
    H --> I["8. Buffer GraphQL<br/>LinkedIn Page"]
    I --> J["9. Telegram Alert<br/>+ Streamlit UI"]
```

---

## Key Features

- **20 AI Categories × 9 Formats:** Rotates across 20 curated AI domains (from *Frontier AI Model Releases* and *Agentic AI* to *LLM Security* and *MCP*) with per-category cooldowns (`5–10` days) and 9 technical post formats.
- **Official Lab & Paper Grounding:** Prioritizes official AI lab blogs for model releases and parses **arXiv Atom XML** for research papers — filtering out low-signal domains.
- **Semantic Deduplication (`pgvector`):** Embeds topics and posts via `gemini-embedding-001` (768-dim) and queries Neon's HNSW cosine index (`vector_cosine_ops`) to prevent duplicate coverage.
- **Anti-Hallucination Cross-Model Critic:** Enforces deterministic checks (`300–2,800` chars, zero banned clichés, live `HTTP 200` source verification) followed by an independent Critic model (`Gemini` ↔ `Groq`) that never grades its own output.
- **Visual Asset Pipeline:** Extracts real `og:image` charts for model releases, generates editorial artwork via **Cloudflare `@cf/leonardo/lucid-origin` + Pillow**, or falls back to a crisp `TakeawayCardGenerator` PNG hosted via Neon `BYTEA` + FastAPI.
- **3-Job CI/CD & Telegram Observability:** GitHub Actions runs `Unit Tests` → `Research, Generate & Publish` → `Telegram Status Summary`, sending rich Telegram alerts on live publish (with post link), Critic/pipeline failures, or OAuth token expiry.
- **Streamlit Monitoring Dashboard:** Interactive UI (`dashboard/app.py`) showing published posts, drafts, average Critic score, category coverage, and pipeline run logs.

---

## Tech Stack (\$0/month)

| Layer | Technology |
| :--- | :--- |
| **Core & Validation** | Python 3.12+, Pydantic v2, Pydantic Settings, `httpx` |
| **Database & Vectors** | Neon Serverless PostgreSQL + `pgvector` (`psycopg[binary]`) |
| **LLMs & Embeddings** | Google Gemini (`gemini-3.5-flash-lite`, `gemini-embedding-001`) + Groq (`openai/gpt-oss-120b`) |
| **Research** | Tavily Search API + arXiv Atom API |
| **Visuals** | Cloudflare Workers AI (`@cf/leonardo/lucid-origin`), Pillow, `og:image` extractor |
| **Publishing & OAuth** | Buffer GraphQL API (`BufferPublisher`), LinkedIn `/rest/posts`, FastAPI on Render |
| **Automation & Alerts** | GitHub Actions (`cron: "30 3 * * 1,3,5"`), Telegram Bot API |
| **Dashboard & Security** | Streamlit, Fernet (`cryptography`) token encryption, `SecretRedactingFilter` |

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

### 3. Launch the Monitoring Dashboard
```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

---

## Project Structure

```text
├── .github/workflows/daily_publish.yml   # 3-job Mon/Wed/Fri IST workflow
├── dashboard/                            # Streamlit monitoring dashboard
├── docs/                                 # Architecture, decisions, progress & interview guide
├── src/
│   ├── config.py                         # Typed environment settings
│   ├── main.py                           # End-to-end pipeline orchestrator & CLI
│   ├── db/                               # Neon schema.sql (7 tables), connection & repository
│   ├── research/                         # Category rotation, Tavily, arXiv & pgvector dedup
│   ├── generation/                       # LLMRouter (Gemini/Groq), prompts & Cross-Model Critic
│   ├── publishing/                       # Image pipeline, Buffer, LinkedIn API & Render FastAPI
│   └── utils/                            # Fernet security, log redaction & Telegram alerts
├── tests/                                # 21 offline unit tests
├── pyproject.toml                        # Dependencies & project metadata
└── render.yaml                           # Render web service configuration
```

---

## Documentation

- [**Complete Project Explanation & Interview Guide**](docs/PROJECT-EXPLANATION-AND-INTERVIEW-GUIDE.md) *(Start-to-finish walkthrough in simple + technical terms)*
- [System Architecture](docs/03-system-architecture.md) · [Database Design](docs/06-database-design.md) · [Architecture Decisions](docs/decisions/ARCHITECTURE-DECISIONS.md)
- [Setup Guide](docs/development/SETUP-GUIDE.md) · [Testing Guide](docs/development/TESTING-GUIDE.md)
- [Project Status](docs/progress/PROJECT-STATUS.md) · [Milestone Tracker](docs/progress/MILESTONE-TRACKER.md) · [Changelog](docs/progress/CHANGELOG.md)
