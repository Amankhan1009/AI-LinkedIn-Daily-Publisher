# 05 — System Workflow

## End-to-End Execution Flow

```mermaid
sequenceDiagram
    participant Cron as cron-job.org (IST)
    participant GHA as GitHub Actions
    participant DB as Neon PostgreSQL
    participant Search as Tavily / arXiv
    participant LLM as Gemini / Groq
    participant LI as LinkedIn Posts API
    participant TG as Telegram Bot

    Cron->>GHA: POST workflow_dispatch
    GHA->>DB: Check oauth_tokens.expires_at
    alt Token expiring in <= 14 days
        GHA->>TG: Send mobile re-auth link
    end
    GHA->>DB: Select overdue AI category
    GHA->>Search: Fetch recent sources & excerpts
    GHA->>DB: pgvector cosine similarity check
    GHA->>LLM: Generate structured LinkedInPostDraft
    GHA->>LLM: Independent Critic fact/quality check
    GHA->>LI: POST /rest/posts (Bearer token)
    LI-->>GHA: 201 Created (urn:li:share/ugcPost)
    GHA->>DB: Save post, embedding, PUBLISHED status, run log
```
