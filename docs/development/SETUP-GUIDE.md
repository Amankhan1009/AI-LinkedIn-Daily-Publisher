# Setup Guide

## Local Environment Setup
1. Clone the repository and enter the project folder.
2. Create and activate the virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies in editable mode:
   ```bash
   pip install -e ".[dev]"
   ```
4. Copy `.env.example` to `.env` and populate secrets:
   - Generate `TOKEN_ENCRYPTION_KEY`:
     ```bash
     python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
     ```
   - Add `DATABASE_URL` from Neon (`neon.tech`), `GEMINI_API_KEY`, `GROQ_API_KEY`, `TAVILY_API_KEY`, LinkedIn OAuth keys, and Telegram Bot credentials.
