# 01 — Project Overview

## Purpose
Build an autonomous, production-quality AI publishing system (**AI LinkedIn Daily Publisher**) that discovers fresh Artificial Intelligence topics, researches credible sources, generates original human-like LinkedIn posts, verifies factual accuracy and originality, and publishes one post per day to a personal LinkedIn profile at **$0/month** infrastructure cost.

## Core Capabilities
1. **AI-Only Topic Discovery:** Covers 19 AI sub-domains across 5 pillars with weighted cooldown rotation.
2. **Grounded Research:** Uses Tavily Search + arXiv/RSS feeds to gather verifiable, up-to-date excerpts and URLs.
3. **Human-Like Content Generation:** Rotates across 9 technical post formats while enforcing strict anti-AI-slop rules.
4. **Quality & Duplicate Gate:** Combines deterministic checks (URL health, length, banned phrases), `pgvector` semantic deduplication, and an independent LLM Critic pass.
5. **Compliant LinkedIn Publishing:** Publishes via LinkedIn's official `POST /rest/posts` API (`w_member_social`).
6. **Mobile OAuth & Telegram Alerts:** Sends 60-day token expiry alerts via Telegram Bot with a one-tap link to a Render Free Tier FastAPI callback service for phone-based re-authentication.
