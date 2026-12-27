# AI Engineering Digest — Complete Project Explanation & Interview Guide

> **Purpose of this document:** A complete, start-to-finish guide to the **AI LinkedIn Daily Publisher (`AI Engineering Digest`)** project. Every concept is explained in **two layers**:
> - **In Simple Words** (for non-technical listeners, recruiters, or quick clarity)
> - **Technical Deep-Dive** (for engineering interviews, system design discussions, and code walkthroughs)

---

## 1. The 30-Second Elevator Pitch

### In Simple Words
I built an autonomous AI publishing system that runs on a schedule (**Monday, Wednesday, and Friday at 9:00 AM IST**) at **\$0/month**. Every run, it searches the web and research papers for fresh AI news, checks its memory so it never repeats an old topic, writes a clean LinkedIn post, gets a *second* AI model to fact-check it, creates or fetches a visual image, publishes it to my LinkedIn Page (**AI Engineering Digest**), and sends me a Telegram notification with the live link — plus a web dashboard to monitor everything.

### Technical Summary
It is a **production-grade, event-driven Python pipeline** orchestrated by **`cron-job.org` + GitHub Actions** (`test → publish → notify`) alongside a separate **Docker CI** workflow (multi-stage non-root image pushed to Docker Hub). Backed by **Neon Serverless PostgreSQL + `pgvector`** (768-dim HNSW cosine similarity deduplication), it uses a **multi-provider LLM router** (`gemini-3.5-flash-lite` primary + Groq `openai/gpt-oss-120b` fallback) with **Pydantic structured outputs**, a **cross-model Critic quality gate**, an **original HTML/CSS + SVG + Playwright Chromium infographic generator** (with Cloudflare `lucid-origin` → `flux-1-schnell` + Pillow fallbacks), **FastAPI on Render** for OAuth & PNG hosting, **Buffer GraphQL API** for LinkedIn Page publishing, **Telegram Bot API** for observability, and a live **Streamlit** dashboard (`https://ai-linkedin-daily-publisher.streamlit.app`).

---

## 2. The Problem It Solves

1. **Consistency is hard:** Posting high-signal technical AI content 3 times a week manually takes hours of reading papers, summarizing, formatting, and designing visuals.
2. **Naive AI bots produce "AI slop":** Simply asking ChatGPT to "write a LinkedIn post about AI" leads to clichés (*"In today's fast-paced world..."*), hallucinated statistics, repeated topics, and zero source citations.
3. **Automation usually costs money:** Hosting servers, databases, image generators, and schedulers typically costs \$20–\$50/month.

**This project solves all three** with grounded live research, vector deduplication, cross-model fact-checking, automated visual generation, and a 100% free-tier cloud architecture.

---

## 3. High-Level Architecture (Start to Finish)

```mermaid
flowchart TD
    A["cron-job.org<br/>(Mon/Wed/Fri 09:00 IST)"] --> B["GitHub Actions Job 1:<br/>pytest -v (22 Unit Tests)"]
    B --> C["Job 2: src/main.py<br/>20h Publish Cooldown"]
    C --> D["Category & Format Selector<br/>(20 AI Categories + 9 Formats)"]
    D --> E["Live Research<br/>Tavily TRUSTED_AI_DOMAINS + arXiv"]
    E --> F["Semantic Deduplication<br/>gemini-embedding-001 + Neon pgvector"]
    F --> G["Content Generator<br/>Gemini 3.5 Flash-Lite / Groq GPT-OSS-120B"]
    G --> H["Quality & Anti-Hallucination Gate<br/>Deterministic Checks + Cross-Model Critic"]
    H -->|Rejected: max 2 revisions| G
    H -->|Approved| I["Visual Asset Pipeline<br/>HTML/CSS + Playwright Infographic -> Cloudflare -> Pillow"]
    I --> J["Save PNG to Neon post_cards<br/>Wake Render /health -> /cards/id.png"]
    J --> K["Publish via Buffer GraphQL<br/>(AI Engineering Digest LinkedIn Page)"]
    K --> L["Persist Post + Run Logs to Neon DB"]
    L --> M["Telegram Bot Alert<br/>(Category, Score, Hook, Live Link)"]
    L --> N["Streamlit Monitoring Dashboard<br/>(ai-linkedin-daily-publisher.streamlit.app)"]
```

---

## 4. Tech Stack & Why Each Tool Was Chosen (\$0/Month)

| Component | Tool / Service | Simple Explanation | Technical Reason |
| :--- | :--- | :--- | :--- |
| **Language & Runtime** | Python 3.12 / 3.14, Pydantic v2 | Core programming language and strict data validation | Strong AI/ML SDK ecosystem; Pydantic enforces strict JSON schemas for LLM outputs |
| **Database & Vector Memory** | **Neon** (Serverless PostgreSQL + `pgvector`) | Cloud database that stores posts and "remembers" past topics by meaning | Serverless free tier, native `vector(768)` column + HNSW cosine index (`vector_cosine_ops`) |
| **Primary & Fallback LLMs** | **Google Gemini** (`gemini-3.5-flash-lite`) + **Groq** (`openai/gpt-oss-120b`) | Two independent AI brains — if one fails, the other takes over | Free tiers, fast inference, and enables **cross-model Critic evaluation** (eliminates self-grading bias) |
| **Embeddings** | Google `gemini-embedding-001` | Turns text into 768 numbers so the DB can compare topic similarity | High-quality 768-dim dense embeddings matching `pgvector` schema |
| **Live Web & Paper Search** | **Tavily API** + **arXiv Atom API** | Searches fresh AI lab blogs and academic papers before writing | Tavily gives clean excerpts + domain filtering (`include_domains` / `exclude_domains`); arXiv provides free paper abstracts |
| **Image Pipeline** | Article `og:image` + **Cloudflare Workers AI** (`@cf/leonardo/lucid-origin`) + **Pillow** | Uses real article charts/images first, or generates a custom branded editorial graphic | Free Cloudflare Workers AI tier + deterministic Pillow typography fallback (`TakeawayCardGenerator`) |
| **LinkedIn Publishing** | **Buffer GraphQL API** (`BufferPublisher`) + LinkedIn Posts API (`LinkedInPublisher`) | Posts automatically to my separate **AI Engineering Digest** LinkedIn Page | LinkedIn restricts Community Management API (`w_organization_social`) to approved businesses; Buffer's free GraphQL API posts cleanly to LinkedIn Pages |
| **Web Server (OAuth & Cards)** | **FastAPI** + Uvicorn on **Render** (Free Tier) | Tiny always-available web endpoint to host generated images and mobile OAuth login | Hosts `/cards/{card_id}.png` from Neon `BYTEA` so Buffer can fetch images via public HTTPS URL |
| **Scheduler & CI/CD** | **GitHub Actions** | Cloud robot that runs tests and executes the pipeline 3x/week | 3-job workflow (`test` → `publish` → `notify`) with encrypted Repository Secrets |
| **Alerts & Monitoring** | **Telegram Bot API** + **Streamlit** | Instant phone notifications + visual analytics dashboard | Zero-cost push alerts via HTTP POST; rapid data dashboard directly over Neon SQL |

---

## 5. Step-by-Step Walkthrough: How One Post Is Born

### Step 1: Trigger & IST Schedule Guard (`src/main.py`, `.github/workflows/daily_publish.yml`)
- **In Simple Words:** GitHub Actions wakes up on Monday, Wednesday, and Friday morning (IST). It first runs all 21 automated tests to make sure nothing is broken, and only then runs the publisher.
- **Technical Details:**
  - `.github/workflows/daily_publish.yml` triggers on `cron: "30 3 * * 1,3,5"` (03:30 UTC = 09:00 AM IST) or manual `workflow_dispatch` (`dry_run`, `force` inputs).
  - Inside `src/main.py`, `ALLOWED_IST_WEEKDAYS = {0, 2, 4}` uses `ZoneInfo("Asia/Kolkata")` to guard against accidental non-schedule live runs unless `--force` is passed.

### Step 2: Topic Category & Format Rotation (`src/research/category_selector.py`, `src/db/repository.py`)
- **In Simple Words:** Instead of posting about random things every day, the system rotates through **20 AI topics** (like LLMs, Agentic AI, RAG, AI Security, Model Releases) and **9 writing styles** (like Technical Explainer, Architecture Breakdown, Mini-Tutorial) so the page stays varied and interesting.
- **Technical Details:**
  - `AI_CATEGORIES` defines 20 seeded categories across 5 pillars (`Core Models & Training`, `Agents & Architectures`, `Engineering & Infrastructure`, `Safety, Security & Governance`, `Trends & Ecosystem`), each with a `cooldown_days` (5, 7, or 10 days).
  - `Repository.get_next_category()` selects the category whose cooldown has elapsed, ordered by `last_used_at ASC NULLS FIRST`.
  - `select_format_for_day()` deterministically rotates across 9 `CONTENT_FORMATS` using `tm_yday % 9` (overridden to `"Research Paper Insight"` when the category is `"AI Research Papers"`).

### Step 3: Live Grounded Research (`src/research/tavily_client.py`, `src/research/arxiv_client.py`)
- **In Simple Words:** Before writing a single word, the system searches the internet for real, recent articles or academic papers. For new AI model releases, it specifically prioritizes official blogs from labs like OpenAI, Anthropic, Google DeepMind, DeepSeek, Qwen, Mistral, and xAI.
- **Technical Details:**
  - For `"Frontier AI Model Releases"`, `TavilyClient.search()` queries `OFFICIAL_AI_LAB_DOMAINS` (`openai.com`, `anthropic.com`, `blog.google`, `deepmind.google`, `ai.meta.com`, `deepseek.com`, `qwenlm.github.io`, `mistral.ai`, `x.ai`, `huggingface.co`) within the last 14 days, falling back to general news if empty.
  - For `"AI Research Papers"`, `ArxivClient` parses the arXiv Atom XML feed.
  - `LOW_SIGNAL_DOMAINS` (e.g., Pinterest, Quora, Reddit, YouTube) are filtered out.

### Step 4: Semantic Deduplication (`src/research/deduplicator.py`)
- **In Simple Words:** It converts the discovered topic into a mathematical fingerprint and checks Neon's database to see if we already posted something too similar recently. If it's a duplicate, it skips it and picks the next fresh article.
- **Technical Details:**
  - `Deduplicator.embed_text()` calls Google's `gemini-embedding-001` model to generate a **768-dimensional vector**.
  - `Repository.find_similar_posts()` runs a `pgvector` cosine distance query (`<=>`) against `posts.embedding` (indexed with `HNSW` `vector_cosine_ops`) to flag topics exceeding the similarity threshold.

### Step 5: Content Generation & LLM Fallback (`src/generation/generator.py`, `src/generation/llm_router.py`)
- **In Simple Words:** Gemini reads the chosen article and writes a crisp, scannable LinkedIn post (hook, core insight, bullet takeaways, question, hashtags, and real source URL). If Gemini is down or hits a rate limit, Groq automatically steps in as backup.
- **Technical Details:**
  - `LLMRouter.generate_structured()` calls `gemini-3.5-flash-lite` with `response_schema` enforcing the `LinkedInPostDraft` Pydantic model.
  - On any exception (API timeout, quota, parse error), it automatically falls back to Groq's `openai/gpt-oss-120b` (with `_extract_json_block()` recovery if JSON is wrapped in markdown).
  - Posts are strictly grounded in the single chosen source URL to prevent mixing facts across unrelated articles.

### Step 6: Quality Control & Anti-Hallucination Gate (`src/generation/quality_gate.py`)
- **In Simple Words:** This is the "editor" step. First, a rule-checker verifies the post isn't too short, too long, full of cheesy clichés, or linking to broken websites. Next, a **different AI model** (if Gemini wrote it, Groq grades it — and vice versa!) acts as a strict Critic, checking every claim against the source text. If it scores poorly or has unsupported claims, the writer gets up to 2 chances to fix it.
- **Technical Details:**
  - `run_deterministic_checks()` enforces:
    - Character length between **300 and 2,800** characters.
    - Zero `BANNED_PHRASES` (e.g., `"in today's fast-paced world"`, `"delve into"`, `"game-changer"`, `"let's dive in"`).
    - Live HTTP `HEAD`/`GET` verification on every URL in `draft.source_urls` (`status_code < 400`).
  - **Cross-Model Critic:** `QualityGate.evaluate()` sets `prefer_groq = (writer_provider == "gemini")` so the **Critic never grades its own output**.
  - If rejected, `src/main.py` runs up to **2 revision iterations** passing `qc.critic.revision_instructions` back to `generator.revise()`. If still rejected, it raises `RuntimeError`, logs `FAILED` to `pipeline_runs`, and alerts Telegram.

### Step 7: Visual Asset Pipeline (`src/publishing/ai_image_generator.py`, `src/publishing/card_generator.py`, `src/publishing/oauth_server.py`)
- **In Simple Words:** Every LinkedIn post gets a clean visual image above the text:
  1. For new AI model releases, it first tries to grab the official chart/cover image (`og:image`) directly from the AI lab's announcement page.
  2. Otherwise, Cloudflare's AI (`@cf/leonardo/lucid-origin`) paints a custom minimal dark editorial background, and Python (`Pillow`) adds clean typography (or falls back to a crisp `TakeawayCardGenerator` PNG).
  3. Because Buffer needs a public HTTPS image link, we save the PNG bytes inside Neon (`post_cards` table) and wake up our Render server (`/health`) so Buffer can download the image from `https://.../cards/{card_id}.png`.
- **Technical Details:**
  - `fetch_article_og_image()` parses `og:image` / `twitter:image` meta tags, skips generic domain logos, and validates minimum dimensions/bytes.
  - `CloudflareImageGenerator` calls Cloudflare Workers AI `@cf/leonardo/lucid-origin` and composites editorial framing via `Pillow`.
  - `repo.save_card(card_id, image_bytes)` stores `BYTEA` in Neon; FastAPI serves it at `GET /cards/{card_id}.png` with `media_type="image/png"`.

### Step 8: Publishing & Notifications (`src/publishing/buffer_client.py`, `src/utils/telegram_notifier.py`)
- **In Simple Words:** Buffer publishes the text + image to my **AI Engineering Digest** LinkedIn Page. Once saved in Neon, my Telegram bot (`@linkedai_daily_aman_bot`) sends me a summary message with the category, Critic score, opening hook, and a direct link to view the post.
- **Technical Details:**
  - `BufferPublisher.publish_post()` sends a GraphQL `createPost` mutation (`schedulingType: "automatic"`, `mode: "shareNow"`) to `https://api.buffer.com`.
  - If Buffer keys are absent, it falls back to `LinkedInPublisher` (official LinkedIn `/rest/posts` + `/rest/images` with encrypted OAuth tokens and 14/7/3/1-day expiry alerts).
  - `TelegramNotifier.send_message()` posts to `https://api.telegram.org/bot<token>/sendMessage` on both `PUBLISHED` and `FAILED` outcomes.

### Step 9: Monitoring Dashboard (`dashboard/app.py`)
- **In Simple Words:** A clean web dashboard built with Streamlit where I can view total published posts, average Critic quality score, pipeline success rate, every post's full text, category usage counts, and execution logs.
- **Technical Details:**
  - Connects directly to Neon PostgreSQL via `psycopg` (`dict_row`).
  - `get_dsn()` resolves `DATABASE_URL` from local `.env` first and safely falls back to `st.secrets` in `try/except` for Streamlit Community Cloud deployment.

---

## 6. Database Schema (`src/db/schema.sql`)

Neon PostgreSQL runs `pgvector` with **7 tables**:

1. `categories`: Tracks the 20 AI topics, pillar grouping, `cooldown_days`, `last_used_at`, and `total_posts`.
2. `topics`: Stores discovered topic title, summary, and `vector(768)` embedding.
3. `research_sources`: Stores unique source URLs, domain, excerpt, and `JSONB` metadata linked to `topics`.
4. `posts`: Stores generated `post_text`, `hashtags` (`JSONB`), `source_urls` (`JSONB`), `embedding vector(768)` (HNSW indexed), `critic_score`, `critic_feedback`, `status` (`DRAFT` / `PUBLISHED`), `linkedin_post_urn`, and `published_at`.
5. `oauth_tokens`: Stores Fernet-encrypted LinkedIn OAuth tokens, `expires_at`, and `last_alert_sent_at`.
6. `pipeline_runs`: Observability table logging `trigger_source`, `status` (`SUCCESS_DRAFT`, `SUCCESS_PUBLISHED`, `FAILED`), `steps_log` (`JSONB`), `error_message`, and `duration_ms`.
7. `post_cards`: Stores generated PNG bytes (`BYTEA`) keyed by `card_id` so Render can serve them statelessly across restarts.

---

## 7. Security & Reliability Practices

- **No Plaintext Secrets:** All keys live in `.env` (gitignored) locally and **GitHub Repository Secrets** in CI/CD.
- **Encryption at Rest (`src/utils/security.py`):** OAuth tokens stored in Postgres are encrypted using **Fernet** (AES-128-CBC + HMAC-SHA256) via `TOKEN_ENCRYPTION_KEY`.
- **Log Redaction (`SecretRedactingFilter`):** Custom Python `logging.Filter` masks `Bearer <token>` headers and sensitive env values so secrets never leak into GitHub Actions logs.
- **CSRF Protection in OAuth (`src/publishing/oauth_server.py`):** OAuth `state` parameters are HMAC-SHA256 signed with a 15-minute TTL (`sign_state` / `verify_state`) and verified using `hmac.compare_digest`.
- **Automated Quality Gate in CI:** GitHub Actions Job 1 runs `pytest -v` (**21 unit tests**) *before* Job 2 (`publish`) is allowed to run.

---

## 8. Key Engineering Challenges & How We Solved Them (Interview Gold!)

### Challenge 1: LinkedIn Company Page API Restrictions
- **Problem:** LinkedIn's direct `w_organization_social` scope (posting to a separate Company/Brand Page) requires formal business app verification, whereas `w_member_social` only posts to a personal profile.
- **Solution:** Implemented both `LinkedInPublisher` (for personal profile OAuth) and `BufferPublisher` (via Buffer's GraphQL API). This allowed autonomous publishing to a dedicated **AI Engineering Digest** LinkedIn Page while tagging the personal profile in the footer.

### Challenge 2: LLM Hallucinations & Self-Grading Bias
- **Problem:** When the same LLM writes and reviews a post, it often overlooks its own fabricated claims or clichés.
- **Solution:** Built a **two-stage Quality Gate**: deterministic rule checks (length, banned phrases, live HTTP URL verification) followed by a **Cross-Model Critic** (`Gemini` writes → `Groq GPT-OSS-120B` critiques, and vice versa) with a 2-attempt revision loop.

### Challenge 3: Hosting Generated Images Without Paid Object Storage (S3/R2)
- **Problem:** Buffer's GraphQL API requires a public HTTPS `image_url`, and GitHub Actions runners are ephemeral (local files disappear when the job ends).
- **Solution:** Stored generated PNG bytes in Neon's `post_cards` (`BYTEA`) table, exposed `GET /cards/{card_id}.png` on the FastAPI Render server, and added a `/health` wake-up request in `src/main.py` before calling Buffer so Render's free tier is awake to serve the image.

### Challenge 4: Generic AI-Generated Graphics for Technical Posts
- **Problem:** Pure text-to-image prompts often produce generic sci-fi graphics unrelated to the specific model release.
- **Solution:** Prioritized extracting real `og:image` / benchmark charts from official AI lab articles for `"Frontier AI Model Releases"`, falling back to Cloudflare `@cf/leonardo/lucid-origin` + Pillow editorial framing, and finally `TakeawayCardGenerator`.

---

## 9. Top 10 Interview Questions & Model Answers

**Q1. Walk me through your AI LinkedIn Daily Publisher architecture.**
> *Answer:* Use the 30-second pitch + trace the flow: GitHub Actions cron (`test` → `publish` → `notify`) → Category/Format rotation → Tavily/arXiv research → Gemini embeddings + `pgvector` HNSW deduplication → Gemini/Groq structured generation → Deterministic + Cross-Model Critic gate → Image pipeline (Neon `BYTEA` + Render FastAPI) → Buffer GraphQL publish → Telegram alert + Streamlit dashboard.

**Q2. How do you prevent your AI from hallucinating or making up facts?**
> *Answer:* Three layers: (1) **Single-source grounding** — the prompt receives only the verified excerpt of one chosen source; (2) **Deterministic checks** — every cited URL is verified live via HTTP `HEAD`/`GET`; (3) **Cross-model Critic** — a separate model (`Groq` vs `Gemini`) scores factual grounding and can trigger up to 2 targeted revisions or reject the run entirely.

**Q3. Why did you use `pgvector` instead of a separate vector database like Pinecone?**
> *Answer:* Simplicity and zero-cost consolidation. Neon PostgreSQL stores both relational state (`categories`, `posts`, `pipeline_runs`, `post_cards`) and `vector(768)` embeddings with HNSW cosine indexes in a single ACID database, avoiding extra network hops and vendor sprawl.

**Q4. How do you handle LLM rate limits or API outages?**
> *Answer:* `LLMRouter` wraps both Google GenAI (`gemini-3.5-flash-lite`) and Groq (`openai/gpt-oss-120b`) behind a unified `generate_structured()` interface using Pydantic schemas. If the primary provider fails, it automatically falls back to the secondary provider and includes regex JSON block recovery (`_extract_json_block`) for resilience.

**Q5. How do you ensure the system doesn't repeat the same topics?**
> *Answer:* Two mechanisms: (1) **Category Cooldowns** in SQL (`cooldown_days` of 5–10 days + `last_used_at ASC NULLS FIRST`), and (2) **Semantic Deduplication** using `gemini-embedding-001` (768-dim) and `pgvector` cosine similarity against previous posts.

**Q6. Why did you split the GitHub Actions workflow into 3 jobs?**
> *Answer:* Separation of concerns and fail-fast safety. `1. Unit Tests` runs `pytest -v` first (`needs: test` gates `2. Research, Generate & Publish`), so broken code can never publish to LinkedIn. `3. Telegram Status Summary` runs with `if: always()` to catch and alert on CI-level failures too.

**Q7. How did you solve image hosting for Buffer without paying for AWS S3?**
> *Answer:* I added a `post_cards` (`BYTEA`) table in Neon and a `GET /cards/{card_id}.png` endpoint on the existing FastAPI Render service. Before calling Buffer, `src/main.py` pings Render's `/health` endpoint to wake it from sleep, ensuring Buffer fetches the image reliably.

**Q8. How are secrets and OAuth tokens protected?**
> *Answer:* Secrets are stored in GitHub Repository Secrets / `.env` (gitignored). LinkedIn OAuth tokens are encrypted at rest with Fernet (AES-128-CBC + HMAC), OAuth `state` tokens are HMAC-SHA256 signed with a 15-minute expiry, and a custom `SecretRedactingFilter` scrubs credentials from logs.

**Q9. How do you test an AI pipeline deterministically without spending API credits in CI?**
> *Answer:* All 21 unit tests in `tests/` mock external HTTP/LLM/DB clients (e.g., testing `LLMRouter` fallback, `QualityGate` cliché/length rules, `Deduplicator` cosine logic, Fernet encryption, HMAC state signing, and `BufferPublisher` GraphQL payloads) so CI runs in under 0.5 seconds at zero cost.

**Q10. What would you add next if you scaled this to a multi-user SaaS?**
> *Answer:* Multi-tenant `users` / `workspaces` tables in Postgres, per-tenant encrypted Buffer/LinkedIn tokens, an async task queue (Celery/Redis or Temporal) instead of single-run cron, human-in-the-loop approval buttons directly in the Telegram bot (inline keyboards), and LinkedIn engagement analytics tracking to feed a reinforcement loop on topic selection.

---

## 10. Project File Map

```text
AI LinkedIn Daily Publisher/
├── .github/workflows/daily_publish.yml   # 3-job Mon/Wed/Fri IST CI/CD pipeline
├── dashboard/
│   ├── app.py                            # Streamlit monitoring UI (Neon metrics, posts, logs)
│   └── requirements.txt                  # Dashboard dependencies
├── docs/                                 # Architecture, decisions, progress & this guide
├── src/
│   ├── config.py                         # Pydantic Settings (.env loader)
│   ├── main.py                           # End-to-end pipeline orchestrator & CLI
│   ├── db/
│   │   ├── schema.sql                    # 7-table Neon + pgvector HNSW schema
│   │   ├── connection.py                 # psycopg connection helper
│   │   └── repository.py                 # CRUD, 20 categories, vector search, run logs
│   ├── research/
│   │   ├── category_selector.py          # 20 categories + 9 content formats rotation
│   │   ├── tavily_client.py              # Tavily web/news search (official AI lab domains)
│   │   ├── arxiv_client.py               # arXiv Atom XML paper fetcher
│   │   ├── deduplicator.py               # gemini-embedding-001 + pgvector similarity guard
│   │   └── schemas.py                    # ResearchSource & ResearchBundle models
│   ├── generation/
│   │   ├── llm_router.py                 # Gemini 3.5 Flash-Lite + Groq GPT-OSS-120B fallback
│   │   ├── prompts.py                    # Grounded writer & strict Critic prompts
│   │   ├── generator.py                  # Draft generation & revision loop
│   │   ├── quality_gate.py               # Deterministic checks + Cross-Model Critic
│   │   └── schemas.py                    # LinkedInPostDraft, CriticEvaluation models
│   ├── publishing/
│   │   ├── ai_image_generator.py         # og:image fetcher + Cloudflare Lucid Origin + Pillow
│   │   ├── card_generator.py             # Fallback Pillow takeaway card renderer
│   │   ├── buffer_client.py              # Buffer GraphQL API publisher (LinkedIn Page)
│   │   ├── linkedin_client.py            # Direct LinkedIn /rest/posts & /rest/images client
│   │   └── oauth_server.py               # Render FastAPI server (/health, OAuth, /cards/*.png)
│   └── utils/
│       ├── security.py                   # Fernet encryption & SecretRedactingFilter
│       └── telegram_notifier.py          # Telegram Bot API alerts
├── tests/                                # 21 unit tests (all passing offline)
├── pyproject.toml                        # Package metadata & dependencies
└── render.yaml                           # Render Blueprint deployment config
```
