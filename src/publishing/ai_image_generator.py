"""Generates custom AI editorial illustrations with a clean Pillow headline overlay."""

import base64
import io
import logging
import re
import textwrap
from urllib.parse import urljoin
import httpx
from PIL import Image, ImageDraw, ImageOps
from pydantic import BaseModel
from src.config import get_settings
from src.generation.llm_router import LLMRouter
from src.publishing.card_generator import _load_font

logger = logging.getLogger(__name__)


class VisualPrompt(BaseModel):
    """Clean, text-free image generation prompt tailored to a LinkedIn post."""

    prompt: str


class CloudflareImageGenerator:
    """Calls Cloudflare Leonardo Lucid Origin and overlays a crisp category + headline banner."""

    MODEL = "@cf/leonardo/lucid-origin"

    def __init__(
        self,
        account_id: str | None = None,
        api_token: str | None = None,
        timeout: float = 45.0,
    ) -> None:
        settings = get_settings()
        self.account_id = account_id if account_id is not None else settings.cloudflare_account_id
        self.api_token = api_token if api_token is not None else settings.cloudflare_api_token
        self.timeout = timeout

    def _build_visual_prompt(self, post_text: str, router: LLMRouter) -> str:
        res, _ = router.generate_structured(
            system_prompt=(
                "Write a concrete, recognizable editorial illustration prompt (like Stripe Press, The Economist, or MIT Tech Review) "
                "that visually represents the specific technical concept in this AI post using tangible objects and clear visual metaphors "
                "(e.g., modular interlocking blocks for agent stacks, a steel vault and laser grid for AI security, an architect blueprint with a magnifying lens for evaluation, or illuminated library shelves for RAG). "
                "Avoid generic abstract glowing crystals, floating polygons, or random sci-fi spheres. "
                "STRICT RULE: Explicitly include 'no text, no words, no letters, no watermarks'."
            ),
            user_prompt=post_text[:900],
            response_model=VisualPrompt,
            temperature=0.4,
        )
        return res.prompt.strip()

    def _overlay_banner(self, raw_bytes: bytes, category_name: str, headline: str) -> bytes:
        base = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
        base = ImageOps.fit(base, (1200, 800), method=Image.Resampling.LANCZOS)

        # Smooth dark gradient scrim over bottom 280px
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)
        for y in range(480, 800):
            alpha = int(235 * min(1.0, (y - 480) / 140.0))
            odraw.line([(0, y), (1200, y)], fill=(11, 17, 32, alpha))

        combined = Image.alpha_composite(base, overlay).convert("RGB")
        draw = ImageDraw.Draw(combined)

        font_badge = _load_font(20, bold=True)
        font_title = _load_font(34, bold=True)
        font_footer = _load_font(18, bold=False)

        badge = category_name.upper()
        draw.rounded_rectangle([(56, 540), (80 + len(badge) * 13, 578)], radius=14, fill="#38BDF8")
        draw.text((70, 548), badge, font=font_badge, fill="#0B1120")

        y = 598
                clean_text = lambda s: s.replace("‑", "-").replace("–", "-").replace("—", "-").replace("’", "'").replace("‘", "'").replace("“", "\"").replace("”", "\"")
        for line in textwrap.wrap(clean_text(headline.strip()), width=54)[:3]:
            draw.text((56, y), line, font=font_title, fill="#F8FAFC")
            y += 44

        draw.text((56, 750), "AI Engineering Digest  •  Curated by Md Aman Alam", font=font_footer, fill="#94A3B8")

        buf = io.BytesIO()
        combined.save(buf, format="PNG")
        return buf.getvalue()

    def generate(
        self,
        post_text: str,
        category_name: str = "Artificial Intelligence",
        headline: str = "",
        router: LLMRouter | None = None,
    ) -> tuple[bytes, str, str] | None:
        """Return (png_bytes, filename, 'image/png') or None if unconfigured."""
        if not self.account_id or not self.api_token:
            return None

        prompt = self._build_visual_prompt(post_text, router or LLMRouter())
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }
        data = None
        last_exc = None
        for model_id in (self.MODEL, "@cf/black-forest-labs/flux-1-schnell"):
            url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model_id}"
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    resp = client.post(url, headers=headers, json={"prompt": prompt, "steps": 4})
                    resp.raise_for_status()
                    data = resp.json()
                    break
            except Exception as exc:
                last_exc = exc
                logger.warning("Cloudflare model %s failed (%s); trying next.", model_id, exc)
        if data is None:
            raise RuntimeError(f"All Cloudflare image models failed: {last_exc}")

        b64_img = data.get("result", {}).get("image")
        if not b64_img:
            raise RuntimeError(f"Cloudflare returned no image payload: {data}")

        raw_bytes = base64.b64decode(b64_img)
        final_png = self._overlay_banner(raw_bytes, category_name, headline or post_text.splitlines()[0])
        logger.info("Generated Lucid Origin + headline banner (%d bytes, image/png)", len(final_png))
        return final_png, "editorial-card.png", "image/png"


def fetch_article_og_image(article_url: str, timeout: float = 12.0) -> tuple[bytes, str, str] | None:
    """Extract the best real chart/image from an article (preferring in-body diagrams over generic thumbnails)."""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; LinkedAIDaily/1.0)"}
    skip_words = ("avatar", "logo", "icon", "badge", "emoji", "social-thumbnails", "opengraph", "githubassets", ".svg")
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
            page = client.get(article_url)
            if not isinstance(page.status_code, int) or page.status_code >= 400 or "text/html" not in str(page.headers.get("content-type", "")) :
                return None

            base_url = str(page.url)
            candidates: list[str] = []
            for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', page.text, re.IGNORECASE):
                src = urljoin(base_url, m.group(1).strip())
                if not any(w in src.lower() for w in skip_words):
                    candidates.append(src)

            og = re.search(
                r'<meta[^>]+(?:property=["\']og:image["\']|name=["\']twitter:image["\'])[^>]+content=["\']([^"\']+)["\']',
                page.text,
                re.IGNORECASE,
            )
            if og:
                og_url = urljoin(base_url, og.group(1).strip())
                if not any(w in og_url.lower() for w in skip_words):
                    candidates.append(og_url)

            for img_url in candidates[:8]:
                try:
                    img_resp = client.get(img_url)
                    ctype = img_resp.headers.get("content-type", "").split(";")[0].strip().lower()
                    if img_resp.status_code < 400 and ctype in {"image/jpeg", "image/png", "image/webp"} and len(img_resp.content) >= 30_000:
                        ext = "png" if ctype == "image/png" else "jpg"
                        return img_resp.content, f"release-cover.{ext}", ctype
                except httpx.HTTPError:
                    continue
            return None
    except Exception:
        return None
