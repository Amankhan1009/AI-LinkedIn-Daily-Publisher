"""Offline unit tests for Milestone 4 content generation and quality gate."""

from unittest.mock import MagicMock
from src.generation.llm_router import LLMRouter
from src.generation.schemas import CriticEvaluation, LinkedInPostDraft
from src.generation.quality_gate import QualityGate, run_deterministic_checks
from src.research.schemas import ResearchBundle, SearchResult


def _sample_draft(body: str | None = None) -> LinkedInPostDraft:
    default_body = (
        "Model Context Protocol (MCP) separates tool discovery from model inference.\n\n"
        "Instead of writing custom glue code for every LLM provider, engineers expose a single "
        "standardized JSON-RPC server that any MCP-compatible client can inspect and call safely.\n\n"
        "This reduces integration boilerplate and makes permission boundaries explicit."
    )
    return LinkedInPostDraft(
        hook="Most AI agent integrations break because tool schemas are hardcoded into prompts.",
        body=body or default_body,
        takeaway="Start by wrapping your internal APIs behind a typed MCP server with strict read-only scopes.",
        hashtags=["AIEngineering", "MCP", "AIAgents"],
        source_urls=["https://example.com/mcp"],
    )


def test_deterministic_checks_catch_cliches_and_short_posts() -> None:
    bad_draft = _sample_draft(body="In today's fast-paced world, let's dive in!")
    errors = run_deterministic_checks(bad_draft, check_urls=False)
    assert any("too short" in e for e in errors)
    assert any("cliché" in e for e in errors)


def test_deterministic_checks_pass_valid_draft() -> None:
    good_draft = _sample_draft()
    errors = run_deterministic_checks(good_draft, check_urls=False)
    assert errors == []


def test_llm_router_falls_back_to_groq_when_gemini_fails() -> None:
    router = LLMRouter(gemini_api_key="fake-gem", groq_api_key="fake-groq")
    router._call_gemini = MagicMock(side_effect=RuntimeError("429 Quota exceeded"))
    expected = _sample_draft()
    router._call_groq = MagicMock(return_value=expected)

    result, provider = router.generate_structured("sys", "user", LinkedInPostDraft)
    assert result == expected
    assert provider.startswith("groq:")


def test_quality_gate_approves_high_scoring_post() -> None:
    mock_router = MagicMock()
    mock_router.generate_structured.return_value = (
        CriticEvaluation(score=9.0, is_grounded=True, is_ai_relevant=True),
        "gemini:gemini-2.5-flash",
    )
    bundle = ResearchBundle(
        category_id=1,
        category_name="Model Context Protocol (MCP)",
        content_format="Architecture Breakdown",
        topic_title="MCP Tool Boundaries",
        topic_summary="Standardizing agent tool calls.",
        sources=[SearchResult(title="MCP", url="https://example.com/mcp", excerpt="MCP uses JSON-RPC.")],
    )
    gate = QualityGate(router=mock_router)
    result = gate.evaluate(bundle, _sample_draft(), check_urls=False)

    assert result.passed is True
    assert result.critic is not None
    assert result.critic.score == 9.0