# Architecture Decisions (ADRs)

## ADR-001: Deterministic Pipeline + PydanticAI over Multi-Agent Swarm
- **Problem:** Orchestrating topic discovery, generation, and verification reliably at `$0`.
- **Alternatives:** LangGraph multi-agent swarm, LangChain, Plain Python + PydanticAI.
- **Chosen:** Deterministic Python + PydanticAI.
- **Reason:** Lower latency, fewer tokens, simpler debugging, and strict schema validation without graph boilerplate.
- **Cost:** `$0`.

## ADR-002: Neon PostgreSQL over Supabase PostgreSQL
- **Problem:** Hosting relational + vector storage on a free tier for a daily job.
- **Alternatives:** Supabase Free Tier, Neon Free Tier.
- **Chosen:** Neon PostgreSQL (`pgvector`).
- **Reason:** 1 GB storage (vs 500 MB) and scale-to-zero without Supabase's 7-day inactivity pause.
- **Cost:** `$0`.

## ADR-003: Gemini 2.5 Flash (Primary) + Groq `openai/gpt-oss-120b` (Fallback)
- **Problem:** Reliable free-tier LLM inference for 1 post/day.
- **Alternatives:** Paid OpenAI, Gemini only, Groq Llama 3.3 70B (deprecated).
- **Chosen:** Gemini 2.5 Flash + Groq `openai/gpt-oss-120b`.
- **Reason:** Large context window on Gemini + fast open-weight fallback on Groq without credit cards.
- **Cost:** `$0`.

## ADR-004: LinkedIn Direct Posts API + Render Mobile OAuth + Telegram Alerts
- **Problem:** Standard LinkedIn apps get 60-day tokens with no refresh token, and user needs to re-auth from a phone without a laptop.
- **Alternatives:** Local-only OAuth script, Buffer GraphQL API.
- **Chosen:** Direct LinkedIn Posts API with a Render Free Tier FastAPI OAuth endpoint and Telegram Bot expiry alerts.
- **Reason:** Zero third-party posting caps, full API control, and one-tap phone re-authentication.
- **Cost:** `$0`.

## ADR-005: Buffer GraphQL API for Separate LinkedIn Page Publishing
- **Problem:** Direct LinkedIn API (`w_member_social`) only posts to a personal profile, which would bury the user's own project posts. Posting to a separate LinkedIn Page directly requires formal Community Management API approval.
- **Alternatives:** Personal profile + Featured pins, Buffer Free Plan GraphQL API (`createPost`).
- **Chosen:** `BufferPublisher` (`src/publishing/buffer_client.py`) targeting a separate LinkedIn Page, with `LINKEDIN_PROFILE_URL` attribution footer.
- **Reason:** Buffer holds official partner approval for LinkedIn Pages on its `$0/month` free plan and eliminates 60-day manual OAuth renewals.
- **Cost:** `$0`.
