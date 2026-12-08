# 06 — Database Design

## Engine & Extensions
- **Provider:** Neon PostgreSQL (Free Tier: 1 GB storage, 100 CU-hours/month, scale-to-zero).
- **Extension:** `vector` (`pgvector`) for 768-dimensional cosine similarity search.

## Tables
1. **`categories`:** `id`, `name` (UNIQUE), `pillar`, `cooldown_days`, `last_used_at`, `total_posts`, `created_at`. Seeded with 19 AI categories.
2. **`topics`:** `id`, `category_id` (FK), `title`, `summary`, `embedding` (`vector(768)`), `status`, `discovered_at`.
3. **`research_sources`:** `id`, `topic_id` (FK), `url` (UNIQUE), `title`, `domain`, `excerpt`, `raw_metadata` (`JSONB`), `fetched_at`.
4. **`posts`:** `id`, `topic_id` (FK), `category_id` (FK), `content_format`, `post_text`, `hashtags` (`JSONB`), `source_urls` (`JSONB`), `embedding` (`vector(768)`), `critic_score`, `critic_feedback` (`JSONB`), `status`, `linkedin_post_urn`, `published_at`, `created_at`.
5. **`oauth_tokens`:** `id`, `provider` (UNIQUE), `member_urn`, `encrypted_access_token`, `expires_at`, `last_alert_sent_at`, `updated_at`.
6. **`pipeline_runs`:** `id`, `run_date`, `trigger_source`, `status`, `steps_log` (`JSONB`), `error_message`, `duration_ms`, `created_at`.

## Indexes
- `idx_categories_last_used` on `categories (last_used_at ASC NULLS FIRST)`
- `idx_posts_status_published` on `posts (status, published_at DESC)`
- `idx_topics_embedding` (`HNSW` `vector_cosine_ops`)
- `idx_posts_embedding` (`HNSW` `vector_cosine_ops`)
