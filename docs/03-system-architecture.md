# 03 — System Architecture

## High-Level Architecture

```mermaid
flowchart TD
    Cron["cron-job.org (Daily IST Trigger)"] -->|workflow_dispatch| GHA["GitHub Actions Runner"]
    GHA --> Pipeline["Python + PydanticAI Pipeline"]

    subgraph PipelineSteps ["Daily Autonomous Pipeline"]
        Cat["1. Category & Format Selector"] --> Res["2. Researcher (Tavily + arXiv/RSS)"]
        Res --> Dedup["3. Duplicate Check (pgvector)"]
        Dedup -->|Duplicate| Res
        Dedup -->|Novel| Gen["4. Post Generator (Gemini 2.5 Flash / Groq gpt-oss-120b)"]
        Gen --> QC["5. Deterministic Checks + LLM Critic"]
        QC -->|Score < 8| Gen
    end

    Pipeline --> DB[("Neon PostgreSQL + pgvector")]
    QC -->|Approved| Pub["LinkedIn Posts API (/rest/posts)"]

    Pub -->|401 / Expiring| Alert["Telegram Bot Alert (with Re-Auth Link)"]
    Alert -->|Tap on Phone every ~55 days| OAuth["Render FastAPI OAuth Callback (Mobile)"]
    OAuth -->|Encrypted Token| DB

    Dash["Optional Streamlit Dashboard"] <--> DB
```

## Components
1. **Scheduler (`cron-job.org` + GitHub Actions):** Triggers `workflow_dispatch` at exact IST time.
2. **Pipeline (`src/`):** Stateless Python CLI running category selection, search, deduplication, generation, quality control, and publishing.
3. **Database (Neon PostgreSQL + `pgvector`):** Stores categories, topics, sources, posts, embeddings, encrypted OAuth tokens, and run logs.
4. **Notifier & Mobile OAuth (`Telegram Bot` + `Render FastAPI`):** Delivers expiry/failure alerts and hosts the public HTTPS OAuth callback for phone-based renewal.
5. **Optional Dashboard (Streamlit Community Cloud):** Read-only/override UI connected to Neon.
