from src.publishing.buffer_client import BufferPublisher
"""Offline unit tests for Milestone 5 LinkedIn publishing, OAuth security, and Telegram alerts."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
import pytest
from src.publishing.linkedin_client import LinkedInPublisher, LinkedInTokenExpiredError
from src.publishing.oauth_server import sign_state, verify_state
from src.utils.security import encrypt_token, generate_fernet_key
from src.utils.telegram_notifier import TelegramNotifier


def test_oauth_state_sign_and_verify() -> None:
    secret = "my-oauth-secret"
    state = sign_state(secret)
    assert verify_state(state, secret) is True
    assert verify_state(state + "tamper", secret) is False


def test_linkedin_publisher_posts_with_required_headers() -> None:
    key = generate_fernet_key()
    encrypted = encrypt_token("live-token-123", key)

    mock_repo = MagicMock()
    mock_repo.get_oauth_token.return_value = {
        "member_urn": "urn:li:person:abc123",
        "encrypted_access_token": encrypted,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=30),
    }

    mock_resp = MagicMock()
    mock_resp.status_code = 201
    mock_resp.headers = {"x-restli-id": "urn:li:share:999888"}
    mock_resp.raise_for_status.return_value = None

    with (
        patch("src.publishing.linkedin_client.get_settings") as mock_settings,
        patch("src.publishing.linkedin_client.httpx.Client") as mock_client_cls,
    ):
        mock_settings.return_value.token_encryption_key = key
        mock_http = mock_client_cls.return_value.__enter__.return_value
        mock_http.post.return_value = mock_resp

        urn = LinkedInPublisher().publish_post(mock_repo, "Hello AI world!")

    assert urn == "urn:li:share:999888"
    call_kwargs = mock_http.post.call_args.kwargs
    assert call_kwargs["headers"]["X-Restli-Protocol-Version"] == "2.0.0"
    assert call_kwargs["json"]["commentary"] == "Hello AI world!"


def test_linkedin_publisher_rejects_expired_token() -> None:
    mock_repo = MagicMock()
    mock_repo.get_oauth_token.return_value = {
        "member_urn": "urn:li:person:abc123",
        "encrypted_access_token": "encrypted",
        "expires_at": datetime.now(timezone.utc) - timedelta(days=1),
    }

    with pytest.raises(LinkedInTokenExpiredError):
        LinkedInPublisher().publish_post(mock_repo, "Test post")


def test_telegram_notifier_sends_expiry_alert() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None

    with patch("src.utils.telegram_notifier.httpx.Client") as mock_client_cls:
        mock_http = mock_client_cls.return_value.__enter__.return_value
        mock_http.post.return_value = mock_resp

        sent = TelegramNotifier(bot_token="bot123", chat_id="chat456").send_token_expiry_alert(
            days_left=7,
            mobile_login_url="https://example.onrender.com/auth/linkedin/login?key=secret",
        )

    assert sent is True
    payload = mock_http.post.call_args.kwargs["json"]
    assert "7 day(s)" in payload["text"]
    assert "example.onrender.com" in payload["text"]

def test_takeaway_card_generator_renders_png() -> None:
    from src.generation.schemas import LinkedInPostDraft
    from src.publishing.card_generator import TakeawayCardGenerator

    draft = LinkedInPostDraft(
        hook="Evaluating AI agents requires checking every tool call.",
        body="→ Log tool schemas\n→ Verify arguments\n→ Measure latency",
        takeaway="Test trajectories, not just final answers.",
        hashtags=["AIEvaluation", "AIAgents"],
        source_urls=["https://example.com"],
    )
    img_bytes, name, ctype = TakeawayCardGenerator().render("AI Evaluation", draft)
    assert ctype == "image/png"
    assert img_bytes[:8] == b"\x89PNG\r\n\x1a\n"


def test_buffer_publisher_publishes_successfully() -> None:
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {"data": {"createPost": {"post": {"id": "buf-123", "status": "sent"}}}}

    with patch("src.publishing.buffer_client.httpx.Client") as mock_client_cls:
        mock_http = mock_client_cls.return_value.__enter__.return_value
        mock_http.post.return_value = mock_resp
        post_id = BufferPublisher(api_key="buf-key", channel_id="chan-1").publish_post("Hello Page!")

    assert post_id == "buf-123"


def test_infographic_html_escapes_and_brands() -> None:
    from src.publishing.infographic_generator import (
        ComparisonPoint,
        FlowStep,
        InfographicSpec,
        PlaybookColumn,
        PlaybookItem,
        render_infographic_html,
    )

    spec = InfographicSpec(
        kicker="ARCHITECTURE",
        title_main="Vector",
        title_accent="RAG",
        lead="Retrieve grounded context safely before calling an LLM <script>alert(1)</script>.",
        meta_pills=["pgvector HNSW", "Hybrid Search", "Zero Hallucinations"],
        topology_title="RAG TOPOLOGY",
        topology_badge="GROUNDED",
        topology_left=["Docs", "APIs", "PDFs"],
        topology_center="RAG",
        topology_center_sub="RETRIEVAL",
        topology_right=["Prompt", "LLM", "Answer"],
        topology_footer_left="Chunk -> Embed",
        topology_footer_right="Top-K cosine match",
        flow_heading="LIFECYCLE",
        flow_steps=[FlowStep(title=f"Step {i}", description="Runs cleanly", tag=f"s{i}") for i in range(1, 5)],
        compare_heading="BEFORE VS AFTER",
        before_title="Without RAG",
        before_badge="Stale",
        before_points=[ComparisonPoint(label="Guessing", detail="Hallucinates facts") for _ in range(3)],
        after_title="With RAG",
        after_badge="Grounded",
        after_points=[ComparisonPoint(label="Cited", detail="Uses live docs") for _ in range(3)],
        playbook_heading="PLAYBOOK",
        playbook_columns=[
            PlaybookColumn(title=f"Col {i}", items=[PlaybookItem(label="Check", detail="Verify") for _ in range(3)])
            for i in range(1, 4)
        ],
        key_takeaway="Ground every answer in retrieved evidence.",
    )
    doc = render_infographic_html("Retrieval-Augmented Generation (RAG)", spec)
    assert "AI Engineering Digest" in doc
    assert "Curated by Md Aman Alam" in doc
    assert "<script>" not in doc
    assert "&lt;script&gt;" in doc
    assert "Retrieval-Augmented Generation (RAG)" in doc
