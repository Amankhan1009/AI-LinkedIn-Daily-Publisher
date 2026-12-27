"""Main CLI orchestrator for the AI LinkedIn Daily Publisher pipeline."""

import argparse
import logging
import time
import uuid
import httpx
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from src.config import get_settings
from src.db.connection import get_connection
from src.db.repository import Repository
from src.generation.generator import PostGenerator
from src.generation.quality_gate import QualityGate
from pathlib import Path
from src.publishing.ai_image_generator import CloudflareImageGenerator, fetch_article_og_image
from src.publishing.card_generator import TakeawayCardGenerator
from src.publishing.infographic_generator import InfographicGenerator
from src.publishing.buffer_client import BufferPublisher
from src.publishing.linkedin_client import LinkedInPublisher
from src.research.arxiv_client import fetch_recent_papers
from src.research.category_selector import select_next_assignment
from src.research.deduplicator import Deduplicator
from src.research.schemas import ResearchBundle
from src.research.tavily_client import TavilyClient
from src.utils.security import configure_logging
from src.utils.telegram_notifier import TelegramNotifier

logger = logging.getLogger(__name__)
ALERT_DAYS = {14, 7, 3, 1, 0}
ALLOWED_IST_WEEKDAYS = {0, 2, 4}  # Mon, Wed, Fri
OFFICIAL_AI_LAB_DOMAINS = [
    "openai.com", "anthropic.com", "blog.google", "deepmind.google",
    "ai.meta.com", "deepseek.com", "qwenlm.github.io", "mistral.ai",
    "x.ai",
]
TRUSTED_AI_DOMAINS = OFFICIAL_AI_LAB_DOMAINS + [
    "nvidia.com", "developer.nvidia.com", "microsoft.com", "aws.amazon.com", "cloud.google.com",
    "arxiv.org", "mit.edu", "stanford.edu", "berkeley.edu", "acm.org", "ieee.org", "nature.com",
    "github.blog", "langchain.com", "blog.langchain.dev", "llamaindex.ai", "lilianweng.github.io",
    "technologyreview.com", "arstechnica.com", "wired.com", "techcrunch.com", "venturebeat.com",
]


def check_token_expiry_and_notify(repo: Repository, notifier: TelegramNotifier) -> None:
    """Send Telegram warning if LinkedIn token expires in 14, 7, 3, 1, or 0 days."""
    token_row = repo.get_oauth_token("linkedin")
    if not token_row:
        logger.warning("No LinkedIn OAuth token stored yet.")
        return

    expires_at = token_row["expires_at"]
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    days_left = (expires_at - datetime.now(timezone.utc)).days

    if days_left in ALERT_DAYS or days_left < 0:
        settings = get_settings()
        base = settings.oauth_base_url.rstrip("/")
        login_url = f"{base}/auth/linkedin/login?key={settings.oauth_login_secret}" if base else "OAuth server URL not set"
        notifier.send_token_expiry_alert(max(days_left, 0), login_url)


def run_pipeline(dry_run: bool = False, trigger_source: str = "cli", category_override: str | None = None, force: bool = False) -> str:
    """Execute one full research -> generate -> verify -> publish cycle."""
    start = time.monotonic()
    settings = get_settings()
    configure_logging(level=settings.log_level, secrets=settings.secret_values())
    notifier = TelegramNotifier()

    with get_connection() as conn:
        repo = Repository(conn)
        try:
            if not dry_run:
                if not settings.buffer_api_key:
                    check_token_expiry_and_notify(repo, notifier)
                if not force:
                    with repo.conn.cursor() as cur:
                        cur.execute(
                            "SELECT 1 FROM posts WHERE status = 'PUBLISHED' AND published_at >= NOW() - INTERVAL '20 hours' LIMIT 1"
                        )
                        if cur.fetchone():
                            logger.info("Skipping publish: a post was already published within the last 20 hours.")
                            return "SKIPPED_RECENTLY_PUBLISHED"

            category, content_format = select_next_assignment(repo)
            if category_override:
                category = {**category, "name": category_override}
            logger.info("Selected category='%s', format='%s'", category["name"], content_format)

            month_year = datetime.now(timezone.utc).strftime("%B %Y")
            is_release = category["name"] == "Frontier AI Model Releases"
            query = (
                f"new AI model launched released benchmark {month_year}"
                if is_release
                else f"{category['name']} AI engineering architecture open source {month_year}"
            )
            tavily = TavilyClient()
            if is_release:
                sources = tavily.search(
                    f"introducing OR announcing OR release model benchmark {month_year}",
                    max_results=7,
                    days=14,
                    include_domains=OFFICIAL_AI_LAB_DOMAINS,
                )
                if not sources:
                    sources = tavily.search(query, max_results=7, days=14, topic="news", include_domains=TRUSTED_AI_DOMAINS)
            else:
                sources = tavily.search(query, max_results=7, days=21, include_domains=TRUSTED_AI_DOMAINS)
            if "Research Paper" in category["name"] or not sources:
                sources = fetch_recent_papers(max_results=5) + sources

            if not sources:
                raise RuntimeError(f"No research sources found for category: {category['name']}")

            dedup = Deduplicator()
            chosen_source = None
            topic_embedding: list[float] = []
            for candidate in sources:
                if len(candidate.excerpt) < 350:
                    continue
                try:
                    with httpx.Client(timeout=8.0, follow_redirects=True) as hc:
                        hr = hc.head(candidate.url)
                        if hr.status_code >= 400:
                            hr = hc.get(candidate.url)
                        if hr.status_code >= 400:
                            logger.info("Skipping unreachable source (%s): %s", hr.status_code, candidate.url)
                            continue
                except httpx.HTTPError:
                    continue
                is_dup, vec = dedup.is_duplicate(repo, f"{candidate.title}. {candidate.excerpt}")
                if not is_dup:
                    chosen_source = candidate
                    topic_embedding = vec
                    break

            if not chosen_source:
                raise RuntimeError("All candidate topics were flagged as semantic duplicates.")

            bundle = ResearchBundle(
                category_id=category["id"],
                category_name=category["name"],
                content_format=content_format,
                topic_title=chosen_source.title,
                topic_summary=chosen_source.excerpt[:400],
                sources=[chosen_source],
            )

            topic_id = repo.save_topic(
                category_id=category["id"],
                title=bundle.topic_title,
                summary=bundle.topic_summary,
                embedding=topic_embedding,
                status="SELECTED",
            )
            for src in bundle.sources:
                repo.save_source(
                    topic_id=topic_id,
                    url=src.url,
                    title=src.title,
                    domain=src.domain,
                    excerpt=src.excerpt,
                    raw_metadata={"source_type": src.source_type, "score": src.score},
                )

            generator = PostGenerator()
            gate = QualityGate()
            draft, writer_provider = generator.generate(bundle)
            qc = gate.evaluate(bundle, draft, check_urls=not dry_run, writer_provider=writer_provider)

            for attempt in range(2):
                if qc.passed:
                    break
                feedback = (
                    "; ".join(qc.deterministic_errors)
                    if qc.deterministic_errors
                    else (qc.critic.revision_instructions if qc.critic else "")
                )
                if not feedback:
                    break
                logger.info("Revising draft (attempt %d/2) based on feedback: %s", attempt + 1, feedback)
                draft, writer_provider = generator.revise(bundle, draft, feedback)
                qc = gate.evaluate(bundle, draft, check_urls=not dry_run, writer_provider=writer_provider)

            if not qc.passed:
                raise RuntimeError(f"QualityGate rejected post: {qc.deterministic_errors or qc.critic}")

            final_text = draft.render_full_post()
            if settings.linkedin_profile_url:
                final_text = f"{final_text}\n\nCurated by Md Aman Alam • {settings.linkedin_profile_url}"
            post_embedding = dedup.embed_text(final_text)

            fetched_image = fetch_article_og_image(chosen_source.url) if is_release else None
            if not fetched_image:
                try:
                    fetched_image = InfographicGenerator(router=generator.router).render(category["name"], draft, final_text)
                except Exception as info_exc:
                    logger.warning("InfographicGenerator failed (%s); falling back to Cloudflare.", info_exc)
            if not fetched_image:
                try:
                    fetched_image = CloudflareImageGenerator().generate(final_text, category_name=category["name"], headline=draft.hook, router=generator.router)
                except Exception as img_exc:
                    logger.warning("Cloudflare FLUX failed (%s); falling back to TakeawayCard.", img_exc)
            if not fetched_image:
                fetched_image = TakeawayCardGenerator().render(category["name"], draft)
            image_bytes = fetched_image[0] if fetched_image else None
            image_content_type = fetched_image[2] if fetched_image else "image/jpeg"
            if dry_run and fetched_image:
                Path("/tmp/preview_linkedin_image.png").write_bytes(image_bytes)
                logger.info("Saved preview image to /tmp/preview_linkedin_image.png (%s)", fetched_image[1])
            linkedin_urn = None
            status = "DRAFT"
            published_at = None
            if not dry_run:
                if settings.buffer_api_key and settings.buffer_channel_id:
                    image_url = None
                    if image_bytes and settings.oauth_base_url:
                        card_id = uuid.uuid4().hex[:16]
                        repo.save_card(card_id, image_bytes)
                        base = settings.oauth_base_url.rstrip("/")
                        try:
                            httpx.get(f"{base}/health", timeout=45.0)
                            image_url = f"{base}/cards/{card_id}.png"
                        except Exception as wake_exc:
                            logger.warning("Could not wake Render for image (%s); posting text-only.", wake_exc)
                    linkedin_urn = BufferPublisher().publish_post(final_text, image_url=image_url)
                else:
                    linkedin_urn = LinkedInPublisher().publish_post(repo, final_text, image_bytes=image_bytes, image_content_type=image_content_type)
                status = "PUBLISHED"
                published_at = datetime.now(timezone.utc)
                repo.mark_category_used(category["id"])

            repo.save_post(
                topic_id=topic_id,
                category_id=category["id"],
                content_format=content_format,
                post_text=final_text,
                hashtags=draft.hashtags,
                source_urls=draft.source_urls,
                embedding=post_embedding,
                critic_score=qc.critic.score if qc.critic else 0.0,
                critic_feedback=qc.critic.model_dump() if qc.critic else {},
                status=status,
                linkedin_post_urn=linkedin_urn,
                published_at=published_at,
            )

            duration_ms = int((time.monotonic() - start) * 1000)
            repo.log_pipeline_run(
                trigger_source=trigger_source,
                status=f"SUCCESS_{status}",
                steps_log={"writer": writer_provider, "critic": qc.provider_used, "urn": linkedin_urn},
                duration_ms=duration_ms,
            )
            if not dry_run:
                critic_score = qc.critic.score if qc.critic else 0.0
                post_link = (
                    f"https://www.linkedin.com/feed/update/{linkedin_urn}/"
                    if str(linkedin_urn).startswith("urn:li:")
                    else "https://www.linkedin.com/company/145603966/posts/"
                )
                notifier.send_message(
                    f"LinkedAI Daily PUBLISHED ({category['name']} | {content_format} | Critic {critic_score:.1f}/10)\n\n"
                    f"{draft.hook[:140]}\n\n"
                    f"View post: {post_link}\n"
                    f"ID: {linkedin_urn}"
                )
            return final_text

        except Exception as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.exception("Pipeline run failed: %s", exc)
            repo.log_pipeline_run(
                trigger_source=trigger_source,
                status="FAILED",
                steps_log={},
                error_message=str(exc),
                duration_ms=duration_ms,
            )
            if not dry_run:
                notifier.send_message(f"LinkedAI Daily FAILED ({trigger_source}): {exc}")
            raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Run AI LinkedIn Daily Publisher")
    parser.add_argument("--dry-run", action="store_true", help="Generate & verify post without publishing to LinkedIn")
    parser.add_argument("--trigger", default="cli", help="Trigger source label for run logs")
    parser.add_argument("--category", default=None, help="Override AI category name for dry-run testing")
    parser.add_argument("--force", action="store_true", help="Publish even if today is not Mon/Wed/Fri IST")
    args = parser.parse_args()

    post_text = run_pipeline(dry_run=args.dry_run, trigger_source=args.trigger, category_override=args.category, force=args.force)
    print("\n" + "=" * 60)
    print("GENERATED LINKEDIN POST" + (" (DRY RUN)" if args.dry_run else " (PUBLISHED)"))
    print("=" * 60)
    print(post_text)
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()