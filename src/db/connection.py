"""PostgreSQL connection helper for Neon with pgvector support."""

from contextlib import contextmanager
from typing import Iterator
import psycopg
from pgvector.psycopg import register_vector
from src.config import get_settings


@contextmanager
def get_connection(database_url: str | None = None, register_vec: bool = True) -> Iterator[psycopg.Connection]:
    """Yield a psycopg connection with optional pgvector type registration."""
    dsn = database_url or get_settings().database_url
    if not dsn:
        raise ValueError("DATABASE_URL is not configured")

    conn = psycopg.connect(dsn)
    try:
        if register_vec:
            try:
                register_vector(conn)
            except psycopg.ProgrammingError:
                # Extension may not exist yet before initial schema migration
                pass
        yield conn
    finally:
        conn.close()