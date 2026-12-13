"""Deterministic validation and independent LLM Critic quality gate."""

import logging
import re
import httpx
from src.generation.llm_router import LLMRouter
from src.generation.schemas import CriticEvaluation, LinkedInPostDraft, QualityCheckResult
from src.generation.prompts import CRITIC_SYSTEM_PROMPT, build_critic_prompt
from src.research.schemas import ResearchBundle

logger = logging.getLogger(__name__)

BANNED_PHRASES: tuple[str, ...] = (
    "in today's fast-paced world",
    "let's dive in",
    "buckle up",
    "delve into",
    "game-changer",
    "revolutionize the",
    "here is how",
    "ever wonder",
    "at their core",
)


def run_deterministic_checks(draft: LinkedInPostDraft, check_urls: bool = True) -> list[str]:
    """Run fast rule-based checks on length, clichés, hashtags, and URL reachability."""
    errors: list[str] = []
    full_text = draft.render_full_post()

    if len(full_text) < 300:
        errors.append(f"Post too short ({len(full_text)} chars; minimum 300)")
    if len(full_text) > 2800:
        errors.append(f"Post too long ({len(full_text)} chars; maximum 2800)")

    lowered = full_text.lower()
    for phrase in BANNED_PHRASES:
        if re.search(rf"\b{re.escape(phrase)}\b", lowered):
            errors.append(f"Contains banned cliché phrase: '{phrase}'")

    if check_urls:
        with httpx.Client(timeout=8.0, follow_redirects=True) as client:
            for url in draft.source_urls:
                try:
                    resp = client.head(url)
                    if resp.status_code >= 400:
                        resp = client.get(url)
                    if resp.status_code >= 400:
                        errors.append(f"Broken source URL ({resp.status_code}): {url}")
                except httpx.HTTPError as exc:
                    errors.append(f"Unreachable source URL ({exc}): {url}")

    return errors


class QualityGate:
    """Runs deterministic checks followed by an independent LLM Critic review."""

    def __init__(self, router: LLMRouter | None = None, min_score: float = 8.0) -> None:
        self.router = router or LLMRouter()
        self.min_score = min_score

    def evaluate(
        self,
        bundle: ResearchBundle,
        draft: LinkedInPostDraft,
        check_urls: bool = True,
        writer_provider: str = "",
    ) -> QualityCheckResult:
        """Evaluate a draft and return QualityCheckResult."""
        det_errors = run_deterministic_checks(draft, check_urls=check_urls)
        if det_errors:
            logger.warning("Deterministic quality checks failed: %s", det_errors)
            return QualityCheckResult(passed=False, deterministic_errors=det_errors)

        critic, provider = self.router.generate_structured(
            system_prompt=CRITIC_SYSTEM_PROMPT,
            user_prompt=build_critic_prompt(bundle, draft.render_full_post()),
            response_model=CriticEvaluation,
            temperature=0.1,
            prefer_groq=writer_provider.startswith("gemini:"),
        )

        passed = critic.is_grounded and critic.is_ai_relevant and critic.score >= self.min_score
        return QualityCheckResult(
            passed=passed,
            deterministic_errors=[],
            critic=critic,
            provider_used=provider,
        )