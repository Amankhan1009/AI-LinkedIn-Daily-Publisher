"""Database repository for schema setup, category rotation, deduplication, and persistence."""

from datetime import datetime
from pathlib import Path
from typing import Any
import json
import psycopg
from psycopg.rows import dict_row

SCHEMA_PATH = Path(__file__).parent / "schema.sql"

AI_CATEGORIES: list[tuple[str, str, int]] = [
    ("Frontier AI Model Releases", "Core Models & Training", 5),
    ("Large Language Models (LLMs)", "Core Models & Training", 7),
    ("Fine-tuning and Model Training", "Core Models & Training", 10),
    ("Open-source AI Models", "Core Models & Training", 7),
    ("AI Research Papers", "Core Models & Training", 7),
    ("Agentic AI", "Agents & Architectures", 7),
    ("Multi-Agent Systems", "Agents & Architectures", 10),
    ("AI Agents and Agent Frameworks", "Agents & Architectures", 7),
    ("Model Context Protocol (MCP)", "Agents & Architectures", 10),
    ("Retrieval-Augmented Generation (RAG)", "Agents & Architectures", 7),
    ("AI Engineering", "Engineering & Infrastructure", 7),
    ("AI Infrastructure", "Engineering & Infrastructure", 10),
    ("AI Evaluation", "Engineering & Infrastructure", 10),
    ("AI Tools and Frameworks", "Engineering & Infrastructure", 7),
    ("AI Security", "Safety, Security & Governance", 10),
    ("LLM Security", "Safety, Security & Governance", 10),
    ("AI Guardrails", "Safety, Security & Governance", 10),
    ("Generative AI", "Trends & Ecosystem", 7),
    ("AI Industry Developments", "Trends & Ecosystem", 7),
    ("Emerging AI Technologies", "Trends & Ecosystem", 10),
]


class Repository:
    """Data-access layer for LinkedAI Daily."""

    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def apply_schema(self) -> None:
        """Execute schema.sql idempotently."""
        sql = SCHEMA_PATH.read_text(encoding="utf-8")
        with self.conn.cursor() as cur:
            cur.execute(sql)
        self.conn.commit()

    def seed_categories(self) -> int:
        """Insert the 19 AI categories if they do not already exist."""
        with self.conn.cursor() as cur:
            for name, pillar, cooldown in AI_CATEGORIES:
                cur.execute(
                    """
                    INSERT INTO categories (name, pillar, cooldown_days)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (name) DO NOTHING
                    """,
                    (name, pillar, cooldown),
                )
        self.conn.commit()
        return len(AI_CATEGORIES)

    def get_next_category(self) -> dict[str, Any] | None:
        """Return the least-recently-used AI category past its cooldown, or oldest overall."""
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, name, pillar, cooldown_days, last_used_at, total_posts
                FROM categories
                WHERE last_used_at IS NULL
                   OR last_used_at <= NOW() - (cooldown_days || ' days')::INTERVAL
                ORDER BY last_used_at ASC NULLS FIRST, total_posts ASC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if row:
                return row

            cur.execute(
                """
                SELECT id, name, pillar, cooldown_days, last_used_at, total_posts
                FROM categories
                ORDER BY last_used_at ASC NULLS FIRST, total_posts ASC
                LIMIT 1
                """
            )
            return cur.fetchone()

    def mark_category_used(self, category_id: int) -> None:
        """Update last_used_at and increment total_posts for a category."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                UPDATE categories
                SET last_used_at = NOW(), total_posts = total_posts + 1
                WHERE id = %s
                """,
                (category_id,),
            )
        self.conn.commit()

    def find_similar_posts(
        self,
        embedding: list[float],
        threshold: float = 0.82,
        days_back: int = 90,
    ) -> list[dict[str, Any]]:
        """Find past posts whose cosine similarity exceeds threshold."""
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, post_text, 1 - (embedding <=> %s::vector) AS similarity
                FROM posts
                WHERE embedding IS NOT NULL
                  AND created_at >= NOW() - (%s || ' days')::INTERVAL
                  AND (1 - (embedding <=> %s::vector)) >= %s
                ORDER BY similarity DESC
                LIMIT 5
                """,
                (embedding, days_back, embedding, threshold),
            )
            return list(cur.fetchall())

    def save_topic(
        self,
        category_id: int,
        title: str,
        summary: str,
        embedding: list[float] | None = None,
        status: str = "DISCOVERED",
    ) -> int:
        """Insert a discovered topic and return its ID."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO topics (category_id, title, summary, embedding, status)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (category_id, title, summary, embedding, status),
            )
            topic_id = cur.fetchone()[0]
        self.conn.commit()
        return int(topic_id)

    def save_source(
        self,
        topic_id: int,
        url: str,
        title: str,
        domain: str,
        excerpt: str,
        raw_metadata: dict[str, Any] | None = None,
    ) -> int:
        """Insert or update a research source and return its ID."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO research_sources (topic_id, url, title, domain, excerpt, raw_metadata)
                VALUES (%s, %s, %s, %s, %s, %s::jsonb)
                ON CONFLICT (url) DO UPDATE SET excerpt = EXCLUDED.excerpt
                RETURNING id
                """,
                (topic_id, url, title, domain, excerpt, json.dumps(raw_metadata or {})),
            )
            source_id = cur.fetchone()[0]
        self.conn.commit()
        return int(source_id)

    def save_post(
        self,
        topic_id: int,
        category_id: int,
        content_format: str,
        post_text: str,
        hashtags: list[str],
        source_urls: list[str],
        embedding: list[float] | None,
        critic_score: float,
        critic_feedback: dict[str, Any],
        status: str = "DRAFT",
        linkedin_post_urn: str | None = None,
        published_at: datetime | None = None,
    ) -> int:
        """Persist a generated or published LinkedIn post and return its ID."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO posts (
                    topic_id, category_id, content_format, post_text, hashtags,
                    source_urls, embedding, critic_score, critic_feedback,
                    status, linkedin_post_urn, published_at
                )
                VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s, %s::jsonb, %s, %s, %s)
                RETURNING id
                """,
                (
                    topic_id,
                    category_id,
                    content_format,
                    post_text,
                    json.dumps(hashtags),
                    json.dumps(source_urls),
                    embedding,
                    critic_score,
                    json.dumps(critic_feedback),
                    status,
                    linkedin_post_urn,
                    published_at,
                ),
            )
            post_id = cur.fetchone()[0]
        self.conn.commit()
        return int(post_id)

    def upsert_oauth_token(
        self,
        provider: str,
        member_urn: str,
        encrypted_access_token: str,
        expires_at: datetime,
    ) -> None:
        """Store or refresh an encrypted OAuth token."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO oauth_tokens (provider, member_urn, encrypted_access_token, expires_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW())
                ON CONFLICT (provider) DO UPDATE SET
                    member_urn = EXCLUDED.member_urn,
                    encrypted_access_token = EXCLUDED.encrypted_access_token,
                    expires_at = EXCLUDED.expires_at,
                    last_alert_sent_at = NULL,
                    updated_at = NOW()
                """,
                (provider, member_urn, encrypted_access_token, expires_at),
            )
        self.conn.commit()

    def get_oauth_token(self, provider: str = "linkedin") -> dict[str, Any] | None:
        """Fetch stored encrypted OAuth token metadata."""
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT provider, member_urn, encrypted_access_token, expires_at, last_alert_sent_at
                FROM oauth_tokens
                WHERE provider = %s
                """,
                (provider,),
            )
            return cur.fetchone()

    def log_pipeline_run(
        self,
        trigger_source: str,
        status: str,
        steps_log: dict[str, Any],
        error_message: str | None = None,
        duration_ms: int | None = None,
    ) -> None:
        """Record a pipeline execution in pipeline_runs."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO pipeline_runs (trigger_source, status, steps_log, error_message, duration_ms)
                VALUES (%s, %s, %s::jsonb, %s, %s)
                """,
                (trigger_source, status, json.dumps(steps_log), error_message, duration_ms),
            )
        self.conn.commit()
    def save_card(self, card_id: str, png_bytes: bytes) -> None:
        """Store a generated takeaway card PNG in Neon."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO post_cards (id, png_bytes)
                VALUES (%s, %s)
                ON CONFLICT (id) DO UPDATE SET png_bytes = EXCLUDED.png_bytes
                """,
                (card_id, png_bytes),
            )
        self.conn.commit()

    def get_card(self, card_id: str) -> bytes | None:
        """Fetch a stored takeaway card PNG by ID."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT png_bytes FROM post_cards WHERE id = %s", (card_id,))
            row = cur.fetchone()
        return bytes(row[0]) if row else None
