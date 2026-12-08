# AI LinkedIn Daily Publisher — Stage 0 Research & Architecture Plan

> [!IMPORTANT]
> **Status:** Research & Architecture Phase Only. No project files, repositories, packages, or system modifications have been created.

---

## Deliverable 1: Comprehensive Research Report

### 1.1 AI Content Categories & Diversity Strategy
To ensure the daily LinkedIn feed stays engaging, authoritative, and strictly focused on Artificial Intelligence without repeating topics, the system should organize content into **19 AI sub-domains** grouped into **5 rotation pillars**:

1. **Core Models & Training:** Large Language Models (LLMs), Fine-tuning & Model Training, Open-source AI Models, AI Research Papers.
2. **Agents & Architectures:** Agentic AI, Multi-Agent Systems, AI Agents & Agent Frameworks, Model Context Protocol (MCP), Retrieval-Augmented Generation (RAG).
3. **Engineering & Infrastructure:** AI Engineering, AI Infrastructure, AI Evaluation, AI Tools & Frameworks.
4. **Safety, Security & Governance:** AI Security, LLM Security, AI Guardrails.
5. **Trends & Ecosystem:** Generative AI, AI Industry Developments, Emerging AI Technologies.

**Diversity & Discovery Mechanism:**
- **Weighted Round-Robin + Cooldown:** Track `last_used_at` and `post_count` per category in PostgreSQL. Select the least-recently-used category (with a minimum 7–10 day cooldown per specific sub-category and 3–4 day cooldown per content format).
- **Multi-Source Discovery:** Combine **Tavily Search** (for fresh industry news, engineering blogs, and product releases) with zero-cost structured feeds such as **arXiv API** (`cs.AI`, `cs.CL`, `cs.LG`), **Hugging Face Daily Papers**, and curated AI engineering RSS feeds.

---

### 1.2 Agent Framework Analysis
We evaluated **LangGraph**, **LangChain**, **PydanticAI**, and **Plain Python**:

- **Plain Python + Pydantic:** Direct SDK calls (`google-genai`, `groq`, `httpx`) with Pydantic models for structured outputs. Zero framework bloat, trivial to debug, predictable execution.
- **PydanticAI:** Built by the Pydantic team; enforces strict type-safe structured outputs and automatic validation retries when an LLM returns malformed JSON. Control flow remains clean Python.
- **LangGraph:** Graph-based stateful orchestration with built-in checkpointing and conditional cycles. Excellent for complex multi-agent loops and human-in-the-loop pauses, but adds conceptual and dependency overhead for a single daily cron job.
- **LangChain:** Huge integration catalog (document loaders, vector stores), but unnecessary abstraction overhead for a pipeline that only needs web search, LLM calls, and PostgreSQL.

**Verdict:** A **multi-agent swarm is NOT necessary** and increases failure modes and token usage. A **deterministic Python pipeline** orchestrated with **PydanticAI** (or plain Python + Pydantic v2) using specialized prompt stages (Topic Selector → Researcher → Writer → Fact/Quality Critic) gives 100% predictability, low latency, and strict schema validation.

---

### 1.3 LLM Providers Comparison (Free-Tier Focus)

| Provider | Notable Free-Tier Models | Documented Free-Tier Limits | Context Window | Credit Card Required? | Key Caveats & Policy Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Gemini API** (AI Studio) | Gemini 2.5 Flash, Gemini 2.5 Flash-Lite, Gemini 2.5 Pro | **Flash / Flash-Lite:** ~10–15 RPM, ~250K TPM, ~250–1,500 RPD.<br>**Pro:** ~5 RPM, ~250K TPM, ~20–100 RPD (resets midnight PT). | Up to 1M tokens (model-dependent) | **No** | Free-tier prompts/responses may be used by Google to improve products. |
| **Groq** | `openai/gpt-oss-120b` (GPT-OSS 120B), `openai/gpt-oss-20b`, Qwen variants | **Text LLMs:** ~10–30 RPM, 1,000 RPD, 8K–15K TPM, 200K–500K TPD (model-dependent). | 8K–128K (model-dependent) | **No** | Very fast inference; lower TPM caps (8K–15K) require concise prompts. |
| **OpenRouter** (`:free`) | Various `:free` open-weight models & `openrouter/free` router | **20 RPM**, **50 RPD** (unfunded account) or **1,000 RPD** (after ≥\$10 lifetime credit purchase). | Varies by model | **No** | Failed requests count toward RPD; negative balance blocks free models. |

**Sufficiency for 1 Post/Day:** A single daily run consumes ~6–12 LLM calls (~15K–40K total tokens). Both **Google Gemini API (Free Tier)** and **Groq (Free Tier)** easily cover this volume. Using **Gemini 2.5 Flash** as primary (large context for reading full research excerpts) and **Groq** as automatic fallback provides zero-cost resilience.

---

### 1.4 Research & Search Tools Comparison

| Tool | Free Tier & Limits | Search Quality & Extraction | Credit Card Required? | Suitability for Daily AI Research |
| :--- | :--- | :--- | :--- | :--- |
| **Tavily AI** | **1,000 API credits/month** (Researcher plan), 100 RPM. (1 credit = basic search; advanced/extract costs more). | Purpose-built for AI agents; returns clean, LLM-ready snippets, relevance scores, and URLs. | **No** | **Best overall.** 1,000 credits/mo ≈ 33 credits/day — more than enough for 3–5 searches/day. |
| **Exa AI** | **\$10/month free credits** (+ \$10 onboarding bonus), 10 QPS (~1,400–2,500 searches/mo). | Neural/semantic search; great for finding technical blog posts and papers. | **No** | **Strong alternative/backup**, especially for deep technical discovery. |
| **SerpAPI** | **250 searches/month**, 50 req/hr. | Raw Google/Bing SERP JSON; requires separate scraping/parsing for article text. | **No** | **Moderate.** 250/mo (~8/day) is tighter and lacks built-in clean content extraction. |
| **Brave Search API** | **\$5/month free credits** (1,000 requests/mo at \$5/1K). | Independent web index, fast JSON results. | **Yes** (mandatory) | **Less ideal** due to mandatory credit card requirement. |
| **arXiv API / RSS** | **Unlimited / Free** (respecting polite rate limits). | Direct access to official AI preprints (`cs.AI`, `cs.CL`, `cs.LG`) and lab blogs. | **No** | **Essential zero-cost supplement** for Research Paper Insights. |

---

### 1.5 Database Comparison (PostgreSQL)

| Feature | Neon PostgreSQL (Free Tier) | Supabase PostgreSQL (Free Tier) |
| :--- | :--- | :--- |
| **Storage Limit** | **1 GB** per project | **500 MB** per project |
| **Compute / Activity** | **100 CU-hours/month** (autoscales up to 2 CU); scales to zero after 5 min idle. | Shared CPU / 500 MB RAM; **pauses entire project after 7 days of inactivity**. |
| **Cold Start** | ~1–2 seconds wake-up on first query. | Manual dashboard unpause required if paused (>7 days idle). |
| **`pgvector` Support** | **Yes** (native, included free) | **Yes** (native, included free) |
| **Credit Card Required?** | **No** | **No** |

**Verdict:** **Neon PostgreSQL** is the better fit. It offers double the storage (1 GB), native `pgvector` for semantic duplicate detection, and **never pauses** your project if you skip a week of runs (a daily 2-minute job uses <2 CU-hours/month out of 100 CU-hours).

---

### 1.6 Scheduling & Automation (IST Execution)

| Option | Cost | IST Scheduling Support | Reliability & Limitations |
| :--- | :--- | :--- | :--- |
| **GitHub Actions** (`on: schedule` + `workflow_dispatch`) | **\$0** (2,000 min/mo private repo; unlimited public) | Cron uses UTC (e.g., 09:00 IST = `30 3 * * *`). | Native `on: schedule` can be delayed 10–60+ min at peak hours and auto-disables after 60 days without git commits. |
| **GitHub Actions + cron-job.org** | **\$0** | Exact IST timezone selection in cron-job.org triggers `workflow_dispatch` via GitHub REST API. | **Eliminates GitHub cron delays** and avoids silent 60-day schedule disablement. |
| **APScheduler / Celery on Render** | **\$0** (750 hrs/mo) | Native IST (`Asia/Kolkata`). | Render free web services **sleep after 15 min** of no inbound HTTP traffic, causing missed APScheduler jobs unless pinged. |

**Verdict:** **GitHub Actions** triggered via **`workflow_dispatch` from cron-job.org** (with native `on: schedule` as a secondary or fallback option) provides **zero-cost, serverless, exact-IST execution** without maintaining an always-on server.

---

### 1.7 Backend & Dashboard
- **Is a backend server required for daily publishing?** **No.** A stateless Python CLI/module executed daily by GitHub Actions reading/writing to Neon PostgreSQL is simpler and more reliable than a 24/7 server.
- **Dashboard (Optional / Lightweight):** **Streamlit Community Cloud** (Free tier: 1 private repo, sleeps after 12h idle, wakes on click) connected to the same Neon PostgreSQL database is ideal for viewing post history, category distribution, error logs, and token expiry countdown.
- **Mobile-Friendly OAuth Re-Authentication (Render Free Tier):** Because LinkedIn requires a browser redirect every 60 days and you may not have your laptop, a tiny **FastAPI OAuth micro-service on Render Free Tier** (`$0/mo`, public HTTPS URL) handles `/auth/linkedin/login` and `/auth/linkedin/callback`. Even though Render sleeps after 15 minutes of inactivity, tapping the link in your **Telegram Bot** wakes it up (~30s), completes LinkedIn OAuth on your phone browser, Fernet-encrypts the new 60-day token into Neon PostgreSQL, and sends a Telegram confirmation.

---

### 1.8 CRITICAL: LinkedIn API & Automatic Publishing Research

#### A. Official LinkedIn Developer Platform (Direct Publishing)
1. **Product & Scope:** Add the self-serve **"Share on LinkedIn"** product in the [LinkedIn Developer Portal](https://www.linkedin.com/developers/). This grants `w_member_social` without partner approval. Also add **"Sign In with LinkedIn using OpenID Connect"** (`openid`, `profile`) to retrieve the member's Person URN (`urn:li:person:{id}`) via `GET https://api.linkedin.com/v2/userinfo`.
2. **Posts API:** Replaces legacy `/v2/ugcPosts` and `/v2/shares`:
   - Endpoint: `POST https://api.linkedin.com/rest/posts`
   - Required Headers: `Authorization: Bearer <TOKEN>`, `Content-Type: application/json`, `X-Restli-Protocol-Version: 2.0.0`, `Linkedin-Version: YYYYMM` (e.g., `202610`).
   - Payload uses `"author": "urn:li:person:{id}"`, `"commentary"`/`"comment"`, `"visibility": "PUBLIC"`, `"lifecycleState": "PUBLISHED"`.
3. **CRITICAL BLOCKER — Token Expiration & Refresh Tokens:**
   - Standard 3-legged OAuth access tokens expire in **60 days** (`expires_in: 5184000` seconds).
   - **Standard developer apps DO NOT receive a `refresh_token`.** Programmatic refresh tokens (365-day TTL) are restricted to approved enterprise/Marketing Developer Platform (MDP) partners.
   - **Operational Impact:** Fully unattended publishing works continuously for **55–60 days**, after which the user must complete a 30-second OAuth login to mint a new 60-day token.
4. **Native Scheduling:** **Not supported** by the Posts API; `PUBLISHED` posts go live immediately when the API is called.
5. **Rate Limits:** Reset daily at midnight UTC; checked at both application and member levels (typically ~100 member-level calls/day on basic tiers; exact quotas visible in Developer Portal → Analytics).
6. **Policies (User Agreement §8.2):** Automated *publishing* via official API is permitted. Automated *engagement* (auto-liking, auto-commenting, auto-DMing), scraping, or browser/cookie automation (Selenium/Playwright) is strictly prohibited and risks permanent account restriction.

#### B. Third-Party Publishing Services Comparison

| Platform | Personal LinkedIn Support | Free Plan Available? | API Access on Free Plan? | Daily/Monthly Limits | LinkedIn Policy Compliance |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Buffer** | **Yes** | **Yes** (up to 3 channels) | **Yes** — GraphQL API (`createPost` with `schedulingType: automatic`) using Personal API Key. | Max **10 queued posts** per channel. | **Compliant** (uses LinkedIn official partner OAuth). |
| **Metricool** | Yes (Paid only) | **No** (LinkedIn excluded from Free tier) | **No** (API restricted to advanced paid tiers). | N/A on Free. | Compliant. |
| **Publer** | **Yes** | **Yes** (up to 3 channels) | **No** (REST API generally requires paid tiers). | Max **10 queued posts**, 24h history, 10 posts/day. | Compliant. |

#### C. Distinction of Publishing Modes
1. **Officially Supported Direct API Publishing:** Your app calls `POST https://api.linkedin.com/rest/posts` directly. Free, zero third-party dependency, full control, but requires a 30-second OAuth re-auth every 60 days.
2. **Authorized Third-Party Integration (Buffer GraphQL API):** Your app calls Buffer's `createPost` mutation; Buffer publishes to LinkedIn using its partner-level OAuth integration (which may avoid 60-day re-auth, subject to Buffer's token persistence and 10-post queue cap).
3. **Native LinkedIn Scheduling:** Manual scheduling inside LinkedIn.com UI only (not exposed via API).
4. **Manual Approval & Publishing:** System generates and stores verified drafts in DB/Dashboard; user reviews and clicks "Publish" (via API or copy-paste).

---

### 1.9 Intelligent Content Generation & Quality Control
**Anti-Generic ("Anti-AI-Slop") Generation Rules:**
- Ground every post in **at least 1–2 retrieved source URLs** from the current run.
- Ban cliché LinkedIn openings (*"In today's fast-paced world..."*, *"Let's dive in 🚀"*, *"Game-changer!"*).
- Enforce **9 rotating formats**: Technical Explainer, AI Industry Update, Research Paper Insight, Mini-Tutorial, Architecture Breakdown, Practical Implementation Lesson, AI Tool Comparison, Interesting Discovery, Emerging Tech Discussion.
- Strict formatting: Hook (1–2 punchy lines) → Context/Insight (short 1–3 line paragraphs) → Practical Takeaway → Source Link(s) → 3–5 targeted hashtags (no stuffing). Length: 900–1,800 characters.

**Quality Control (Deterministic + 1 Independent LLM Critic):**
Instead of multiple redundant QC agents, use a **two-stage gate**:
1. **Deterministic Validator (Python):**
   - Character count check (300–2,800 chars), hashtag count (2–5), banned-phrase regex check.
   - HTTP `HEAD`/`GET` check on every cited URL to guarantee no 404/broken links.
   - **Duplicate Detection:** Compute text embedding (via Gemini `text-embedding-004` free tier) and query Neon `pgvector` cosine similarity against past 90 days of `topics` and `posts` (reject if similarity > 0.82).
2. **Single Independent LLM Critic (Verification Pass):**
   - Receives *only* the retrieved source excerpts + the generated draft.
   - Scores (0–10) and checks: factual grounding (no invented stats/benchmarks), AI relevance, originality, and tone. Rejects or triggers 1 targeted revision loop if score < 8.

---

### 1.10 Security Best Practices
- **Never commit secrets:** Store `.env` locally (gitignored) and use **GitHub Actions Encrypted Secrets** for CI/CD runs.
- **OAuth Token Encryption:** Encrypt the LinkedIn `access_token` at rest in Neon PostgreSQL using **Fernet symmetric encryption (`cryptography` library)** with a `TOKEN_ENCRYPTION_KEY` stored only in GitHub Secrets.
- **Token Expiry Monitoring & Telegram Alerts:** Store `expires_at` in `oauth_tokens`. Send an automated **Telegram Bot** message at **14, 7, 3, and 1 days** before expiration (and immediately on `401`) containing a direct mobile-friendly re-authentication link to the Render FastAPI OAuth endpoint.
- **OAuth Endpoint Protection:** Protect `/auth/linkedin/login` with a signed HMAC token/secret parameter and verify the OAuth `state` parameter on callback to prevent CSRF or unauthorized token overwrites.
- **Log Redaction:** Use a custom Python `logging.Filter` to mask Bearer tokens, API keys, and DSNs from all stdout/stderr logs (critical since GitHub Actions logs are persisted).
- **Retries:** Exponential backoff with jitter (`tenacity`) on HTTP `429` / `5xx` errors; never retry `401 Unauthorized` blindly (alert immediately instead).

---

## Deliverable 2: Technology Comparison Matrix

| Layer | Candidate | Pros | Cons | Free-Tier Limits | Cost | Card Req? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Orchestration** | **Python + PydanticAI** | Type-safe schemas, minimal bloat, easy debugging | Less built-in graph checkpointing | Open-source (Apache/MIT) | \$0 | No |
| **Orchestration** | LangGraph | Stateful cycles, built-in HITL checkpointing | Graph boilerplate overkill for 1/day cron | Open-source | \$0 | No |
| **Primary LLM** | **Google Gemini 2.5 Flash** | Huge context, strong reasoning & embeddings | Free-tier data may be used for improvement | ~10–15 RPM, ~250–1,500 RPD | \$0 | No |
| **Fallback LLM** | **Groq (`openai/gpt-oss-120b`)** | Ultra-fast inference, reliable backup | Lower TPM (8K–15K) | ~10–30 RPM, 1,000 RPD | \$0 | No |
| **Search API** | **Tavily AI** | LLM-ready clean snippets, high relevance | 1,000 credits/mo cap | 1,000 credits/mo, 100 RPM | \$0 | No |
| **Backup Search** | Exa AI | Semantic/neural search, \$10/mo free | Credits don't roll over | \$10/mo (~1,400–2,500 searches) | \$0 | No |
| **Database** | **Neon PostgreSQL** | 1 GB storage, `pgvector`, never pauses >7d | ~1–2s cold start after 5m idle | 1 GB storage, 100 CU-hrs/mo | \$0 | No |
| **Database** | Supabase PostgreSQL | Built-in Auth/Storage/BaaS | **Pauses after 7 days inactivity**, 500 MB | 500 MB, 2 projects | \$0 | No |
| **Scheduler** | **GitHub Actions + cron-job.org** | Zero hosting cost, exact IST timing | 60-day repo commit rule (mitigated by dispatch) | 2,000 min/mo (private repo) | \$0 | No |
| **Publishing** | **LinkedIn Posts API** | Official, direct, zero 3rd-party dependency | **60-day token expiry (no refresh token)** | ~100 member calls/day | \$0 | No |
| **Publishing Alt** | **Buffer GraphQL API** | Official partner OAuth, avoids 60-day re-auth | 10-post queue cap, 3rd-party dependency | 3 channels, 10 queued posts | \$0 | No |
| **Dashboard** | **Streamlit Community Cloud** | Free hosting, fast Python UI | 1 private repo limit, sleeps after 12h | 1 private app, ~2.7 GB RAM | \$0 | No |

---

## Deliverable 3: Recommended Architecture

### Components & Responsibilities
1. **Scheduler (`cron-job.org` + GitHub Actions):** Fires daily at configurable IST (e.g., `09:00 IST`) via `workflow_dispatch`.
2. **Pipeline Orchestrator (Python + PydanticAI):**
   - **Category & Topic Selector:** Queries Neon for least-recently-used AI category and selects a format.
   - **Researcher:** Queries Tavily (+ arXiv/RSS for paper categories), extracts clean content & URLs.
   - **Duplicate Guard:** Embeds candidate topic (`text-embedding-004`) and checks `pgvector` cosine similarity against past posts.
   - **Content Generator:** Produces a structured LinkedIn post draft (hook, body, takeaway, sources, hashtags) using Gemini 2.5 Flash (fallback: Groq).
   - **Quality & Fact Gate:** Runs deterministic checks (length, banned phrases, live URL check) + single LLM Critic pass against source excerpts.
3. **Publisher Adapter (Strategy Pattern):**
   - **Primary:** `LinkedInDirectPublisher` (`POST /rest/posts` with Fernet-decrypted token from Neon).
   - **Optional Fallback/Alternative:** `BufferGraphQLPublisher` (`createPost` mutation).
4. **Database (Neon PostgreSQL + `pgvector`):** Persists categories, topics, sources, posts, embeddings, OAuth tokens, and run/error logs.
5. **Notifier & Mobile OAuth Service:** **Telegram Bot** sends failure alerts and 60-day expiry warnings with a one-tap link to a lightweight **FastAPI OAuth service on Render Free Tier**, allowing you to re-authenticate directly from your phone. Optional Streamlit dashboard for reviewing history.

```mermaid
flowchart TD
    Cron["cron-job.org (Daily IST Trigger)"] -->|workflow_dispatch| GHA["GitHub Actions Runner"]
    GHA --> Pipeline["Python + PydanticAI Pipeline"]

    subgraph PipelineSteps ["Daily Autonomous Pipeline"]
        Cat["1. Category & Format Selector"] --> Res["2. Researcher (Tavily + arXiv/RSS)"]
        Res --> Dedup["3. Duplicate Check (pgvector)"]
        Dedup -->|Duplicate| Res
        Dedup -->|Novel| Gen["4. Post Generator (Gemini Flash / Groq)"]
        Gen --> QC["5. Deterministic Checks + LLM Critic"]
        QC -->|Score < 8| Gen
    end

    Pipeline --> DB[("Neon PostgreSQL + pgvector")]
    QC -->|Approved| Pub{"Publishing Adapter"}
    Pub -->|Primary| LI["LinkedIn Posts API (/rest/posts)"]
    Pub -->|Alternative| Buf["Buffer GraphQL API"]

    LI -->|401 / Expiring| Alert["Telegram Bot Alert (with Re-Auth Link)"]
    Alert -->|Tap on Phone every ~55 days| OAuth["Render FastAPI OAuth Callback (Mobile)"]
    OAuth -->|Encrypted Token| DB

    Dash["Optional Streamlit Dashboard"] <--> DB
```

---

## Deliverable 4: End-to-End Workflow (Daily Trigger to Publication)

1. **Trigger (09:00 IST):** `cron-job.org` sends an HTTP `POST` to GitHub's `workflow_dispatch` endpoint, launching the GitHub Actions workflow.
2. **Initialization & Token Health Check:** Pipeline loads secrets from GitHub Actions, connects to Neon PostgreSQL, and checks `oauth_tokens.expires_at`. If `< 10 days` remain, it dispatches a warning notification; if expired, it aborts publishing and sends an urgent re-auth alert (still saving the generated draft as `READY_FOR_MANUAL_POST`).
3. **Category & Format Selection:** Queries `categories` to pick the most overdue AI category (e.g., `Model Context Protocol`) and a non-repeating format (e.g., `Architecture Breakdown`).
4. **Topic Discovery & Research:** Calls Tavily Search (`search_depth="advanced"`, `topic="news"` or general) + optional arXiv/RSS fetch to gather 3–5 recent, credible sources.
5. **Semantic Duplicate Check:** Generates an embedding for the candidate topic summary and queries `posts` via `pgvector` (`1 - (embedding <=> $1) > 0.82`). If too similar to a post from the last 90 days, it picks the next candidate topic (up to 3 retries).
6. **Draft Generation:** Sends the verified source excerpts, category, format, and anti-AI-slop prompt rules to **Gemini 2.5 Flash** (falling back to **Groq** on `429`/`5xx`). Outputs a strict Pydantic `LinkedInPostDraft` object.
7. **Quality Control Gate:**
   - Deterministic checks: character length, 3–5 hashtags, no banned clichés, and HTTP `200` verification on cited URLs.
   - Independent LLM Critic verifies factual alignment against the retrieved source text (0–10 score). If `< 8`, runs 1 revision pass with critic feedback.
8. **Publication:** Decrypts the LinkedIn OAuth token from Neon and calls `POST https://api.linkedin.com/rest/posts` with `Linkedin-Version` and `X-Restli-Protocol-Version: 2.0.0`.
9. **Persistence & Logging:** Saves the topic, source URLs, generated post, embedding vector, LinkedIn post URN (`x-restli-id` header), and `PUBLISHED` status in Neon. Logs run metrics (tokens, latency, status) with secrets redacted.

---

## Deliverable 5: Database Design (PostgreSQL + `pgvector`)

Enable extension: `CREATE EXTENSION IF NOT EXISTS vector;`

| Table | Key Columns | Purpose & Relationships |
| :--- | :--- | :--- |
| **`categories`** | `id` (PK), `name` (UNIQUE), `pillar`, `cooldown_days`, `last_used_at`, `total_posts` | Tracks the 19 AI categories and enforces rotation. |
| **`topics`** | `id` (PK), `category_id` (FK), `title`, `summary`, `embedding` (`vector(768)`), `status`, `discovered_at` | Stores discovered topics and their vector embeddings for deduplication. |
| **`research_sources`** | `id` (PK), `topic_id` (FK), `url` (UNIQUE), `title`, `domain`, `excerpt`, `raw_metadata` (`JSONB`), `fetched_at` | Stores verified source URLs and excerpts used to ground posts. |
| **`posts`** | `id` (PK), `topic_id` (FK), `category_id` (FK), `content_format`, `post_text`, `hashtags` (`JSONB`), `source_urls` (`JSONB`), `embedding` (`vector(768)`), `critic_score`, `critic_feedback` (`JSONB`), `status` (`DRAFT`/`APPROVED`/`PUBLISHED`/`FAILED`), `linkedin_post_urn`, `published_at`, `created_at` | Core table of generated & published posts, QC scores, and embeddings. |
| **`oauth_tokens`** | `id` (PK), `provider` (`linkedin`/`buffer`), `member_urn`, `encrypted_access_token`, `expires_at`, `last_alert_sent_at`, `updated_at` | Securely stores Fernet-encrypted tokens and expiry timestamps. |
| **`pipeline_runs`** | `id` (PK), `run_date`, `trigger_source`, `status`, `steps_log` (`JSONB`), `error_message`, `duration_ms`, `created_at` | Audit trail for scheduling history, retries, and error logs. |

**Key Indexes:**
- `CREATE INDEX idx_posts_embedding ON posts USING hnsw (embedding vector_cosine_ops);`
- `CREATE INDEX idx_topics_embedding ON topics USING hnsw (embedding vector_cosine_ops);`
- `CREATE INDEX idx_posts_status_published ON posts (status, published_at DESC);`
- `CREATE INDEX idx_categories_last_used ON categories (last_used_at ASC NULLS FIRST);`

---

## Deliverable 6: Proposed Project Folder Structure

*(Conceptual layout only — no files created)*

```text
ai-linkedin-daily-publisher/
├── .github/
│   └── workflows/
│       └── daily_publish.yml          # GitHub Actions cron + workflow_dispatch
├── src/
│   ├── __init__.py
│   ├── config.py                      # Pydantic Settings (env vars & secrets)
│   ├── main.py                        # CLI entrypoint for daily pipeline
│   ├── db/
│   │   ├── connection.py              # Async/sync PostgreSQL pool (Neon)
│   │   ├── models.py                  # SQLAlchemy / SQLModel / dataclass schemas
│   │   ├── migrations/                # SQL or Alembic migrations
│   │   └── repository.py              # CRUD + pgvector similarity queries
│   ├── research/
│   │   ├── category_selector.py       # Weighted rotation & cooldown logic
│   │   ├── tavily_client.py           # Tavily search & extract wrapper
│   │   ├── feeds_client.py            # arXiv API & AI RSS fallback
│   │   └── deduplicator.py            # Embedding + pgvector similarity guard
│   ├── generation/
│   │   ├── llm_router.py              # Gemini primary + Groq fallback client
│   │   ├── prompts.py                 # Format templates & anti-slop rules
│   │   ├── generator.py               # Structured Pydantic post generation
│   │   └── quality_gate.py            # Deterministic checks + LLM Critic
│   ├── publishing/
│   │   ├── base.py                    # Abstract Publisher interface
│   │   ├── linkedin_client.py         # Official Posts API (/rest/posts)
│   │   ├── oauth_server.py            # FastAPI mobile OAuth service (Render Free Tier)
│   │   └── buffer_client.py           # Optional Buffer GraphQL adapter
│   └── utils/
│       ├── security.py                # Fernet encryption & log secret filter
│       └── telegram_notifier.py       # Telegram Bot alerts & re-auth links
├── dashboard/
│   └── app.py                         # Optional Streamlit monitoring UI
├── tests/
│   ├── test_quality_gate.py
│   ├── test_deduplicator.py
│   └── test_linkedin_client.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## Deliverable 7: Implementation Roadmap

| Milestone | What We Will Build | Why Required | Technologies | Expected Output | How We Will Test | Depends On |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1: Foundation & Config** | Repo structure, `pyproject.toml`, `.env.example`, secret-redacting logger, Fernet utility. | Safe config & secret hygiene from day 1. | Python 3.12, Pydantic Settings, `cryptography` | Working CLI skeleton & masked logs. | Unit tests on Fernet encrypt/decrypt & log masking. | None |
| **M2: Neon DB & Schema** | Neon setup, `pgvector` extension, tables, indexes, and repository layer. | Persistent memory & duplicate prevention. | Neon PostgreSQL, `psycopg`/`asyncpg`, `pgvector` | All 6 tables seeded with 19 AI categories. | Integration test inserting/querying dummy vectors. | M1 |
| **M3: Research & Dedup** | Category selector, Tavily client, arXiv/RSS client, embedding deduplicator. | Grounded, fresh, non-duplicate AI topics. | Tavily API, `httpx`, Gemini Embeddings | Validated `ResearchBundle` for a chosen category. | Run CLI `--dry-run-research`, inspect retrieved URLs. | M2 |
| **M4: Content & QC Gate** | LLM router (Gemini + Groq), 9 format prompts, deterministic validator, LLM Critic. | High-signal, accurate, human-like posts. | `google-genai`, `groq`, PydanticAI | Validated `LinkedInPostDraft` passing score ≥ 8. | Unit tests for banned phrases/URLs + live dry-run draft. | M3 |
| **M5: LinkedIn OAuth & API** | LinkedIn Developer App setup, FastAPI mobile OAuth service (Render Free Tier), encrypted token storage, `/rest/posts` client. | Compliant direct publishing + phone re-auth without a laptop. | LinkedIn Posts API, OAuth 2.0, FastAPI, Render Free Tier | Public HTTPS callback URL + first test post published to personal LinkedIn. | Complete OAuth flow from mobile browser + publish test post. | M2 |
| **M6: E2E Pipeline & Alerts** | `main.py` orchestrating M3→M5, retry logic, Telegram Bot expiry & failure alerts. | Unattended reliability & instant mobile notifications. | `tenacity`, Telegram Bot API | Single command runs full daily cycle + sends Telegram alerts. | Full dry-run + test Telegram expiry alert with mobile OAuth link. | M3, M4, M5 |
| **M7: Automation (IST)** | GitHub Actions workflow + `cron-job.org` `workflow_dispatch` trigger. | \$0 daily execution at exact IST time. | GitHub Actions, `cron-job.org` | Automated daily run at configured IST hour. | Manual dispatch test + observe next scheduled IST run. | M6 |
| **M8: Dashboard (Optional)** | Streamlit Cloud UI for post history, category stats, and manual draft override. | Visibility & easy monitoring. | Streamlit, Neon DB | Live private dashboard URL. | Open dashboard, verify live DB metrics & logs. | M2, M6 |

---

## Deliverable 8: Risk and Limitation Report

1. **LinkedIn 60-Day OAuth Token Expiry (Highest Operational Risk):** Standard apps receive no refresh token. If the user ignores the 10-day expiry warning, automated publishing will fail with `401` on day 61 until re-authenticated. *Mitigation:* Automated multi-day alerts + optional Buffer GraphQL fallback.
2. **LinkedIn Spam / Account Restriction Risk:** Rapid, repetitive, or low-quality automated posting can trigger reach throttling or account warnings. *Mitigation:* Strict 1 post/day cap, no automated likes/comments/DMs, `pgvector` deduplication, and LLM Critic gate.
3. **Free-Tier API Quotas & Policy Shifts:** Gemini, Groq, and Tavily can adjust free-tier RPM/RPD or model availability without long notice. *Mitigation:* Abstracted `LLMRouter` (Gemini ↔ Groq ↔ OpenRouter) and `SearchRouter` (Tavily ↔ Exa ↔ arXiv).
4. **GitHub Actions Scheduling Quirks:** Native `on: schedule` suffers 10–60 min delays and disables after 60 days without repo commits. *Mitigation:* Trigger `workflow_dispatch` externally via `cron-job.org`.
5. **Security Risks:** Leaking `LINKEDIN_ACCESS_TOKEN` or `DATABASE_URL` in CI logs. *Mitigation:* Fernet encryption at rest + strict log redaction filter + GitHub Encrypted Secrets.
6. **Long-Term Operational Costs:** At 1 post/day, all selected services stay within **\$0/month** free tiers. If scaling to multiple accounts or heavy research, paid tiers would start around \$5–\$30/month (Tavily PayG + Neon Launch).

---

## Deliverable 9: Final Recommendation

| Criterion | Assessment |
| :--- | :--- |
| **Recommended Stack** | **Python 3.12 + PydanticAI** · **Gemini 2.5 Flash** (primary) + **Groq (`openai/gpt-oss-120b`)** (fallback) · **Tavily AI** + **arXiv/RSS** · **Neon PostgreSQL (`pgvector`)** · **GitHub Actions + `cron-job.org`** · **LinkedIn Official Posts API** (with **Buffer GraphQL API** as optional zero-reauth alternative). |
| **Reliability** | High: deterministic pipeline + Pydantic validation + multi-provider LLM fallback + Neon never pauses. |
| **Cost** | **\$0/month** with **no credit card required** across every core service. |
| **Technical Feasibility** | Verified against current official docs. The only human touchpoint is a 30-second OAuth login once every ~55 days (if using Direct LinkedIn API). |
| **Security & Maintainability** | Fernet-encrypted tokens, GitHub Secrets, clean modular Python, and ~15–20 files total — easy to understand and extend step-by-step. |
