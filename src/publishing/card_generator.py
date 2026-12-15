"""Generates a clean 1200x627 dark-mode LinkedIn takeaway card using Pillow."""

import io
import textwrap
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont

ACCENT_COLORS = [
    ("#38BDF8", "#0EA5E9"),  # Sky Blue
    ("#34D399", "#10B981"),  # Emerald
    ("#A78BFA", "#8B5CF6"),  # Violet
    ("#FBBF24", "#F59E0B"),  # Amber
]
from src.generation.schemas import LinkedInPostDraft


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


class TakeawayCardGenerator:
    """Renders a minimal, high-contrast 1200x627 PNG card from a LinkedInPostDraft."""

    WIDTH = 1200
    HEIGHT = 627

    def render(self, category_name: str, draft: LinkedInPostDraft) -> tuple[bytes, str, str]:
        img = Image.new("RGB", (self.WIDTH, self.HEIGHT), color="#0B1120")
        draw = ImageDraw.Draw(img)

        # Subtle inner card & left accent bar
        draw.rounded_rectangle([(40, 40), (1160, 587)], radius=20, fill="#111827", outline="#1E293B", width=2)
        idx = (datetime.now(timezone.utc).timetuple().tm_yday + len(category_name)) % len(ACCENT_COLORS)
        bar_color, badge_color = ACCENT_COLORS[idx]
        draw.rounded_rectangle([(40, 40), (52, 587)], radius=6, fill=bar_color)

        font_badge = _load_font(20, bold=True)
        font_title = _load_font(34, bold=True)
        font_bullet = _load_font(22, bold=False)
        font_footer = _load_font(18, bold=False)

        # Category badge
        badge_text = category_name.upper()
        draw.rounded_rectangle([(84, 72), (108 + len(badge_text) * 13, 110)], radius=14, fill=badge_color)
        draw.text((98, 80), badge_text, font=font_badge, fill="#0B1120")

        # Headline (hook)
        y = 138
                clean_text = lambda s: s.replace("‑", "-").replace("–", "-").replace("—", "-").replace("’", "'").replace("‘", "'").replace("“", "\"").replace("”", "\"")
        for line in textwrap.wrap(clean_text(draft.hook.strip()), width=48)[:3]:
            draw.text((84, y), line, font=font_title, fill="#F8FAFC")
            y += 44

        # Extract up to 3 bullet lines from body
        y += 18
        bullets = [ln.strip() for ln in draft.body.splitlines() if ln.strip().startswith(("→", "-", "•"))]
        if not bullets:
            bullets = [draft.takeaway.strip()]

        for bullet in bullets[:3]:
            wrapped = textwrap.wrap(bullet, width=74)[:2]
            for idx, wline in enumerate(wrapped):
                draw.text((84 if idx == 0 else 108, y), wline, font=font_bullet, fill="#CBD5E1")
                y += 32
            y += 10

        # Footer
        draw.text((84, 534), "AI Engineering Digest  •  Curated by Md Aman Alam", font=font_footer, fill="#94A3B8")

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue(), "takeaway-card.png", "image/png"
