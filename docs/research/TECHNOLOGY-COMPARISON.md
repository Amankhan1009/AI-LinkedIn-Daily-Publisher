# Technology Comparison

| Layer | Selected | Alternatives Evaluated | Selection Rationale |
| :--- | :--- | :--- | :--- |
| **Framework** | Python + PydanticAI | LangGraph, LangChain | Zero graph overhead, strict Pydantic validation |
| **Primary LLM** | Gemini 2.5 Flash | OpenAI, OpenRouter | 1M context, generous free tier, no card |
| **Fallback LLM** | Groq (`openai/gpt-oss-120b`) | Llama 3.3 70B (deprecated) | Fast open-weight backup, 1,000 RPD free |
| **Search** | Tavily AI + arXiv/RSS | Exa AI, SerpAPI, Brave | 1,000 clean LLM-ready credits/mo free |
| **Database** | Neon PostgreSQL (`pgvector`) | Supabase PostgreSQL | 1 GB storage, never pauses after 7 days |
| **Scheduler** | GitHub Actions + `cron-job.org` | APScheduler on Render | Exact IST timing, zero sleeping server issues |
| **Publisher** | LinkedIn Posts API | Buffer GraphQL, Metricool, Publer | Direct official API, no 10-post queue cap |
