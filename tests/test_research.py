"""Offline unit tests for Milestone 3 research and deduplication modules."""

from unittest.mock import MagicMock, patch
from src.research.arxiv_client import fetch_recent_papers
from src.research.category_selector import CONTENT_FORMATS, select_format_for_day, select_next_assignment
from src.research.deduplicator import Deduplicator
from src.research.tavily_client import TavilyClient


def test_format_rotation_covers_all_formats() -> None:
    formats = {select_format_for_day(i) for i in range(len(CONTENT_FORMATS))}
    assert len(formats) == 9


def test_select_next_assignment_prefers_paper_insight() -> None:
    mock_repo = MagicMock()
    mock_repo.get_next_category.return_value = {"id": 4, "name": "AI Research Papers"}
    category, fmt = select_next_assignment(mock_repo)
    assert category["id"] == 4
    assert fmt == "Research Paper Insight"


def test_tavily_client_normalizes_results() -> None:
    fake_json = {
        "results": [
            {
                "title": "MCP Protocol Deep Dive",
                "url": "https://www.example.com/mcp-guide",
                "content": "Model Context Protocol standardizes tool connections.",
                "score": 0.95,
            }
        ]
    }
    mock_response = MagicMock()
    mock_response.json.return_value = fake_json
    mock_response.raise_for_status.return_value = None

    with patch("src.research.tavily_client.httpx.Client") as mock_client_cls:
        mock_client_cls.return_value.__enter__.return_value.post.return_value = mock_response
        client = TavilyClient(api_key="test-key")
        results = client.search("Model Context Protocol")

    assert len(results) == 1
    assert results[0].domain == "example.com"
    assert results[0].score == 0.95


def test_arxiv_client_parses_atom_xml() -> None:
    sample_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>http://arxiv.org/abs/2612.00001v1</id>
        <title>  Efficient Multi-Agent Routing  </title>
        <summary>  We propose a deterministic routing scheme.  </summary>
      </entry>
    </feed>"""
    mock_response = MagicMock()
    mock_response.text = sample_xml
    mock_response.raise_for_status.return_value = None

    with patch("src.research.arxiv_client.httpx.Client") as mock_client_cls:
        mock_client_cls.return_value.__enter__.return_value.get.return_value = mock_response
        papers = fetch_recent_papers()

    assert len(papers) == 1
    assert papers[0].title == "Efficient Multi-Agent Routing"
    assert papers[0].source_type == "arxiv"


def test_deduplicator_flags_similar_post() -> None:
    dedup = Deduplicator(api_key="fake-key")
    dedup.embed_text = MagicMock(return_value=[0.1] * 768)
    mock_repo = MagicMock()
    mock_repo.find_similar_posts.return_value = [{"id": 12, "similarity": 0.89}]

    is_dup, vec = dedup.is_duplicate(mock_repo, "Test AI topic")
    assert is_dup is True
    assert len(vec) == 768