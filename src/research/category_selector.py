"""Category and content-format rotation selector."""

from datetime import datetime, timezone
from src.db.repository import Repository

CONTENT_FORMATS: list[str] = [
    "Technical Explainer",
    "AI Industry Update",
    "Research Paper Insight",
    "Mini-Tutorial",
    "Architecture Breakdown",
    "Practical Implementation Lesson",
    "AI Tool Comparison",
    "Interesting Discovery",
    "Emerging Tech Discussion",
]


def select_format_for_day(day_index: int | None = None) -> str:
    """Rotate deterministically across the 9 content formats based on day of year."""
    if day_index is None:
        day_index = datetime.now(timezone.utc).timetuple().tm_yday
    return CONTENT_FORMATS[day_index % len(CONTENT_FORMATS)]


def select_next_assignment(repo: Repository) -> tuple[dict, str]:
    """Return (category_row, content_format) for today's run."""
    category = repo.get_next_category()
    if not category:
        raise RuntimeError("No AI categories found in database. Seed categories first.")

    if "Research Paper" in category["name"]:
        content_format = "Research Paper Insight"
    else:
        content_format = select_format_for_day()

    return category, content_format