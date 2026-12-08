"""Tests for database schema and repository definitions."""

from src.db.repository import AI_CATEGORIES, SCHEMA_PATH


def test_schema_contains_all_tables_and_pgvector() -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    assert "CREATE EXTENSION IF NOT EXISTS vector;" in sql
    for table in (
        "categories",
        "topics",
        "research_sources",
        "posts",
        "oauth_tokens",
        "pipeline_runs",
    ):
        assert f"CREATE TABLE IF NOT EXISTS {table}" in sql


def test_ai_categories_count_and_uniqueness() -> None:
    assert len(AI_CATEGORIES) == 19
    names = [name for name, _, _ in AI_CATEGORIES]
    assert len(set(names)) == 19