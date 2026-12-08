"""Zero-cost arXiv API client for AI research paper discovery."""

import logging
import xml.etree.ElementTree as ET
import httpx
from src.research.schemas import SearchResult

logger = logging.getLogger(__name__)
ARXIV_API_URL = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def fetch_recent_papers(
    search_query: str = "cat:cs.AI OR cat:cs.CL OR cat:cs.LG",
    max_results: int = 5,
    timeout: float = 20.0,
) -> list[SearchResult]:
    """Fetch recent AI papers from arXiv and normalize them into SearchResult items."""
    params = {
        "search_query": search_query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    }

    with httpx.Client(timeout=timeout) as client:
        response = client.get(ARXIV_API_URL, params=params)
        response.raise_for_status()

    root = ET.fromstring(response.text)
    papers: list[SearchResult] = []

    for entry in root.findall("atom:entry", ATOM_NS):
        title_el = entry.find("atom:title", ATOM_NS)
        summary_el = entry.find("atom:summary", ATOM_NS)
        id_el = entry.find("atom:id", ATOM_NS)

        title = " ".join((title_el.text or "").split()) if title_el is not None else ""
        summary = " ".join((summary_el.text or "").split()) if summary_el is not None else ""
        url = (id_el.text or "").strip() if id_el is not None else ""

        if title and summary and url:
            papers.append(
                SearchResult(
                    title=title,
                    url=url,
                    excerpt=summary[:1500],
                    score=1.0,
                    source_type="arxiv",
                )
            )

    logger.info("arXiv returned %d papers", len(papers))
    return papers