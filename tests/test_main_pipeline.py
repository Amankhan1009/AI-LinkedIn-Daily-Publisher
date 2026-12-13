"""Offline end-to-end test for src/main.py pipeline."""

from unittest.mock import MagicMock, patch
from src.generation.schemas import CriticEvaluation, LinkedInPostDraft, QualityCheckResult
from src.main import run_pipeline
from src.research.schemas import SearchResult


def test_run_pipeline_dry_run_succeeds_end_to_end() -> None:
    mock_conn = MagicMock()
    mock_repo = MagicMock()
    mock_repo.save_topic.return_value = 10

    sample_source = SearchResult(
        title="AI Agent Evaluation Guide",
        url="https://example.com/eval-guide",
        excerpt="Evaluating tool-calling agents requires deterministic trajectory checks. " * 6,
        score=0.9,
    )
    sample_draft = LinkedInPostDraft(
        hook="Most AI agent failures happen silently inside tool calls.",
        body=(
            "Evaluating agentic workflows is different from standard LLM benchmarks.\n\n"
            "Instead of grading only the final answer, teams now check tool-selection accuracy, "
            "argument schemas, and retry behavior across multi-step trajectories."
        ),
        takeaway="Log every intermediate tool call and assert schema validity before judging final output.",
        hashtags=["AIEngineering", "AIEvaluation", "AIAgents"],
        source_urls=["https://example.com/eval-guide"],
    )
    sample_qc = QualityCheckResult(
        passed=True,
        critic=CriticEvaluation(score=9.2, is_grounded=True, is_ai_relevant=True),
        provider_used="gemini:gemini-2.5-flash",
    )

    with (
        patch("src.main.get_connection") as mock_get_conn,
        patch("src.main.Repository", return_value=mock_repo),
        patch("src.main.select_next_assignment", return_value=({"id": 12, "name": "AI Evaluation"}, "Technical Explainer")),
        patch("src.main.TavilyClient") as mock_tavily_cls,
        patch("src.main.Deduplicator") as mock_dedup_cls,
        patch("src.main.PostGenerator") as mock_gen_cls,
        patch("src.main.QualityGate") as mock_gate_cls,
        patch("src.main.TakeawayCardGenerator") as mock_img_cls,
        patch("src.main.httpx.Client") as mock_http_cls,
    ):
        mock_get_conn.return_value.__enter__.return_value = mock_conn
        mock_tavily_cls.return_value.search.return_value = [sample_source]
        mock_dedup_cls.return_value.is_duplicate.return_value = (False, [0.1] * 768)
        mock_dedup_cls.return_value.embed_text.return_value = [0.2] * 768
        mock_gen_cls.return_value.generate.return_value = (sample_draft, "gemini:gemini-2.5-flash")
        mock_gate_cls.return_value.evaluate.return_value = sample_qc
        mock_img_cls.return_value.render.return_value = (b"png", "card.png", "image/png")
        mock_http_cls.return_value.__enter__.return_value.head.return_value = MagicMock(status_code=200)

        output = run_pipeline(dry_run=True, trigger_source="pytest")

    assert "Most AI agent failures" in output
    mock_repo.save_post.assert_called_once()
    mock_repo.log_pipeline_run.assert_called_once()