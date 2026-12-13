"""Streamlit monitoring dashboard for AI Engineering Digest / LinkedAI Daily."""

import os
import psycopg
import streamlit as st
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

st.set_page_config(
    page_title="AI Engineering Digest — Publisher Dashboard",
    page_icon="🤖",
    layout="wide",
)


def get_dsn() -> str:
    """Resolve DATABASE_URL from local .env or Streamlit secrets."""
    env_dsn = os.getenv("DATABASE_URL", "")
    if env_dsn:
        return env_dsn
    try:
        if "DATABASE_URL" in st.secrets:
            return str(st.secrets["DATABASE_URL"])
    except Exception:
        pass
    return ""


@st.cache_data(ttl=60)
def load_dashboard_data(dsn: str) -> dict:
    """Fetch posts, categories, and pipeline run logs from Neon PostgreSQL."""
    with psycopg.connect(dsn) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT p.id, c.name AS category, p.content_format, p.post_text,
                       p.critic_score, p.status, p.linkedin_post_urn,
                       p.source_urls, p.published_at, p.created_at
                FROM posts p
                JOIN categories c ON p.category_id = c.id
                ORDER BY p.created_at DESC
                LIMIT 100
                """
            )
            posts = list(cur.fetchall())

            cur.execute(
                """
                SELECT name, pillar, cooldown_days, total_posts, last_used_at
                FROM categories
                ORDER BY total_posts DESC, name ASC
                """
            )
            categories = list(cur.fetchall())

            cur.execute(
                """
                SELECT id, run_date, trigger_source, status, duration_ms, error_message, created_at
                FROM pipeline_runs
                ORDER BY created_at DESC
                LIMIT 50
                """
            )
            runs = list(cur.fetchall())

    return {"posts": posts, "categories": categories, "runs": runs}


st.title("AI Engineering Digest — Autonomous Publisher")
st.caption("Powered by Gemini 3.5 Flash-Lite, Groq GPT-OSS-120B, Tavily, Neon pgvector, Cloudflare Lucid Origin & Buffer")

dsn = get_dsn()
if not dsn:
    st.error("DATABASE_URL is not configured in .env or Streamlit Secrets.")
    st.stop()

if st.button("Refresh Data"):
    st.cache_data.clear()

data = load_dashboard_data(dsn)
posts = data["posts"]
categories = data["categories"]
runs = data["runs"]

published_posts = [p for p in posts if p["status"] == "PUBLISHED"]
draft_posts = [p for p in posts if p["status"] == "DRAFT"]
scores = [float(p["critic_score"]) for p in posts if p["critic_score"] is not None]
avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0
success_runs = [r for r in runs if str(r["status"]).startswith("SUCCESS")]
success_rate = round((len(success_runs) / len(runs)) * 100, 1) if runs else 100.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Published Posts", len(published_posts))
col2.metric("Drafts Saved", len(draft_posts))
col3.metric("Avg Critic Score", f"{avg_score} / 10")
col4.metric("Pipeline Success Rate", f"{success_rate}%")

tab_posts, tab_cats, tab_runs = st.tabs(["Post History", "AI Category Coverage", "Pipeline Run Logs"])

with tab_posts:
    status_filter = st.selectbox("Filter by status", ["ALL", "PUBLISHED", "DRAFT"])
    filtered = posts if status_filter == "ALL" else [p for p in posts if p["status"] == status_filter]
    if not filtered:
        st.info("No posts found yet.")
    for post in filtered:
        header = f"[{post['status']}] {post['category']} • {post['content_format']} • Critic: {post['critic_score']}/10"
        with st.expander(header, expanded=(post == filtered[0])):
            st.text(post["post_text"])
            st.caption(f"Created: {post['created_at']} | Post ID/URN: {post['linkedin_post_urn'] or 'N/A'}")

with tab_cats:
    st.subheader("Coverage Across 20 AI Categories")
    st.bar_chart({c["name"]: c["total_posts"] for c in categories})
    st.dataframe(categories, use_container_width=True)

with tab_runs:
    st.subheader("Recent GitHub Actions & CLI Runs")
    st.dataframe(runs, use_container_width=True)