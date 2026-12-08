# 07 — API Integrations

| Integration | Purpose | Endpoint / SDK | Auth Mechanism |
| :--- | :--- | :--- | :--- |
| **Google Gemini API** | Primary generation, critic & embeddings | `google-genai` (`gemini-2.5-flash`, `text-embedding-004`) | `GEMINI_API_KEY` |
| **Groq API** | Fallback LLM | `groq` (`openai/gpt-oss-120b`) | `GROQ_API_KEY` |
| **Tavily Search** | AI web research & excerpt extraction | `https://api.tavily.com/search` | `TAVILY_API_KEY` |
| **arXiv API** | AI research paper discovery | `http://export.arxiv.org/api/query` | None (public) |
| **LinkedIn Posts API** | Direct personal profile publishing | `POST https://api.linkedin.com/rest/posts` | OAuth 2.0 Bearer (`w_member_social`) + `Linkedin-Version` + `X-Restli-Protocol-Version: 2.0.0` |
| **LinkedIn UserInfo** | Retrieve Person URN | `GET https://api.linkedin.com/v2/userinfo` | OAuth 2.0 Bearer (`openid`, `profile`) |
| **Telegram Bot API** | Expiry warnings & failure alerts | `POST https://api.telegram.org/bot<TOKEN>/sendMessage` | `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` |
