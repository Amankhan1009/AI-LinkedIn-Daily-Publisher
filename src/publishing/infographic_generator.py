"""Original HTML/CSS + SVG editorial blueprint infographic generator for AI Engineering Digest."""

import html
import logging
import shutil
import subprocess
import tempfile
from pathlib import Path
from pydantic import BaseModel, Field
from src.generation.llm_router import LLMRouter
from src.generation.schemas import LinkedInPostDraft

logger = logging.getLogger(__name__)

MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Distinct original editorial accent palettes rotated by pillar / category
PALETTES: dict[str, dict[str, str]] = {
    "teal": {
        "accent": "#0d9488",
        "accent_dark": "#0f766e",
        "accent_bright": "#14b8a6",
        "accent_soft": "#f0fdfa",
        "accent_border": "#99f6e4",
        "accent_chip_text": "#115e59",
        "highlight": "#f59e0b",
        "highlight_dark": "#d97706",
        "highlight_soft": "#fffbeb",
        "highlight_border": "#fde68a",
        "highlight_light": "#fcd34d",
        "glow": "rgba(20, 184, 166, 0.24)",
        "glow_text": "#5eead4",
    },
    "cobalt": {
        "accent": "#2563eb",
        "accent_dark": "#1d4ed8",
        "accent_bright": "#3b82f6",
        "accent_soft": "#eff6ff",
        "accent_border": "#bfdbfe",
        "accent_chip_text": "#1e40af",
        "highlight": "#0d9488",
        "highlight_dark": "#0f766e",
        "highlight_soft": "#f0fdfa",
        "highlight_border": "#99f6e4",
        "highlight_light": "#5eead4",
        "glow": "rgba(59, 130, 246, 0.24)",
        "glow_text": "#93c5fd",
    },
    "emerald": {
        "accent": "#059669",
        "accent_dark": "#047857",
        "accent_bright": "#10b981",
        "accent_soft": "#ecfdf5",
        "accent_border": "#a7f3d0",
        "accent_chip_text": "#065f46",
        "highlight": "#d97706",
        "highlight_dark": "#b45309",
        "highlight_soft": "#fffbeb",
        "highlight_border": "#fde68a",
        "highlight_light": "#fcd34d",
        "glow": "rgba(16, 185, 129, 0.24)",
        "glow_text": "#6ee7b7",
    },
    "slate_amber": {
        "accent": "#0f766e",
        "accent_dark": "#115e59",
        "accent_bright": "#2dd4bf",
        "accent_soft": "#f0fdfa",
        "accent_border": "#99f6e4",
        "accent_chip_text": "#134e4a",
        "highlight": "#e11d48",
        "highlight_dark": "#be123c",
        "highlight_soft": "#fff1f2",
        "highlight_border": "#fecdd3",
        "highlight_light": "#fda4af",
        "glow": "rgba(45, 212, 191, 0.24)",
        "glow_text": "#5eead4",
    },
}


def pick_palette(category_name: str) -> dict[str, str]:
    """Deterministically map an AI category name to one of the brand palettes."""
    lower = category_name.lower()
    if any(k in lower for k in ("security", "guardrail", "safety", "evaluation")):
        return PALETTES["slate_amber"]
    if any(k in lower for k in ("model", "llm", "fine-tuning", "training", "paper", "open-source")):
        return PALETTES["cobalt"]
    if any(k in lower for k in ("rag", "retrieval", "infrastructure", "engineering", "tool")):
        return PALETTES["emerald"]
    return PALETTES["teal"]


class FlowStep(BaseModel):
    title: str = Field(description="2-3 word step name")
    description: str = Field(description="Short sentence, max 11 words")
    tag: str = Field(description="Short snake_case or technical badge, max 16 chars")


class ComparisonPoint(BaseModel):
    label: str = Field(description="2-3 word bold label")
    detail: str = Field(description="Short detail, max 11 words")


class PlaybookItem(BaseModel):
    label: str = Field(description="2-3 word bold label")
    detail: str = Field(description="Short detail, max 11 words")


class PlaybookColumn(BaseModel):
    title: str = Field(description="2-3 word column heading")
    items: list[PlaybookItem] = Field(min_length=3, max_length=3)


class InfographicSpec(BaseModel):
    """Structured content driving the AI Engineering Digest HTML/CSS blueprint."""

    kicker: str = Field(description="2-3 word uppercase label, e.g. 'ARCHITECTURE EXPLAINER'")
    title_main: str = Field(description="Short primary headline, 1-2 words")
    title_accent: str = Field(description="Colored accent word(s), 1-2 words")
    lead: str = Field(description="Concise 1-sentence summary, 16-24 words")
    meta_pills: list[str] = Field(min_length=3, max_length=3, description="3 short technical tags, 2-3 words each")

    topology_title: str = Field(description="Short label, e.g. 'SYSTEM TOPOLOGY'")
    topology_badge: str = Field(description="Short badge, max 14 chars")
    topology_left: list[str] = Field(min_length=3, max_length=3, description="3 short input/host labels, max 13 chars each")
    topology_center: str = Field(description="1 short hub word/acronym, max 7 chars")
    topology_center_sub: str = Field(description="Short sub-label, max 11 chars")
    topology_right: list[str] = Field(min_length=3, max_length=3, description="3 short output/target labels, max 13 chars each")
    topology_footer_left: str = Field(description="Short summary, max 22 chars")
    topology_footer_right: str = Field(description="Short outcome, max 22 chars")

    flow_heading: str = Field(description="Short section title, e.g. 'REQUEST LIFECYCLE'")
    flow_steps: list[FlowStep] = Field(min_length=4, max_length=4)

    compare_heading: str = Field(description="Short comparison title, e.g. 'BEFORE VS. AFTER'")
    before_title: str = Field(description="Max 26 chars")
    before_badge: str = Field(description="Short pill, max 20 chars")
    before_points: list[ComparisonPoint] = Field(min_length=3, max_length=3)
    after_title: str = Field(description="Max 26 chars")
    after_badge: str = Field(description="Short pill, max 20 chars")
    after_points: list[ComparisonPoint] = Field(min_length=3, max_length=3)

    playbook_heading: str = Field(description="Short section title, e.g. 'PRODUCTION PLAYBOOK'")
    playbook_columns: list[PlaybookColumn] = Field(min_length=3, max_length=3)

    key_takeaway: str = Field(description="Crisp 1-sentence takeaway, 14-22 words")


INFOGRAPHIC_SYSTEM_PROMPT = (
    "You convert a Critic-approved AI engineering LinkedIn post into concise, ultra-scannable JSON "
    "for an original editorial architecture infographic ('AI Engineering Digest'). "
    "STRICT GROUNDING & ACCURACY RULES:\n"
    "1. Use ONLY facts, tools, architectures, and concepts EXPLICITLY stated in the provided post. "
    "NEVER invent fake numbers, benchmarks, percentages, unmentioned companies, or extra features "
    "(e.g., do not add 'Threat Tracking' or 'SIEM' if the post only says 'isolation monitoring').\n"
    "2. BANNED OVERCLAIMS: Never write absolute guarantees such as 'zero leaks', 'zero risk', "
    "'100% secure', 'eliminates all', 'guaranteed', 'unhackable', or 'always prevents'. Use precise "
    "engineering wording like 'reduced risk', 'strict controls', 'scoped access', or 'validated isolation'.\n"
    "3. Keep every single field concise and strictly within the requested word/char limits so nothing wraps awkwardly.\n"
    "4. Use plain ASCII hyphens (-) and straight quotes (') — no special Unicode dashes.\n"
    "5. Write like a senior systems engineer creating a clean, accurate ByteByteGo/Stripe Engineering field guide."
)


def _esc(text: str) -> str:
    """Normalize punctuation and HTML-escape untrusted LLM strings."""
    cleaned = (
        text.replace("\u2011", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .strip()
    )
    return html.escape(cleaned, quote=True)


def render_infographic_html(category_name: str, spec: InfographicSpec) -> str:
    """Render InfographicSpec into a crisp 1080x1350 editorial HTML document."""
    p = pick_palette(category_name)
    step_icons = [
        f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0b1220" stroke-width="2.2"><rect x="3" y="4" width="18" height="14" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/></svg>',
        f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="{p["accent"]}" stroke-width="2.2"><circle cx="12" cy="12" r="3"/><path d="M12 2v4m0 12v4M2 12h4m12 0h4"/></svg>',
        f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="{p["highlight_dark"]}" stroke-width="2.2"><rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/></svg>',
        f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="{p["accent"]}" stroke-width="2.2"><polyline points="20 6 9 17 4 12"/></svg>',
    ]
    step_classes = ["slate", "", "amber", ""]
    arrow_colors = [p["accent"], p["accent"], p["highlight"]]

    flow_parts: list[str] = []
    for idx, step in enumerate(spec.flow_steps):
        cls = step_classes[idx]
        flow_parts.append(
            f'<div class="p-node {cls}">'
            f'<div><div class="p-top"><span class="p-index">STEP 0{idx + 1}</span>'
            f'<div class="p-ico">{step_icons[idx]}</div></div>'
            f'<div class="p-title">{_esc(step.title)}</div>'
            f'<div class="p-desc">{_esc(step.description)}</div></div>'
            f'<span class="p-tag">{_esc(step.tag)}</span></div>'
        )
        if idx < 3:
            flow_parts.append(
                '<div class="p-arrow">'
                f'<svg width="24" height="14" viewBox="0 0 24 14" fill="none">'
                f'<path d="M1 7h20m-5-5l5 5-5 5" stroke="{arrow_colors[idx]}" stroke-width="2.2" '
                'stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
            )

    def _cmp_rows(points: list[ComparisonPoint], mark: str) -> str:
        return "".join(
            f'<div class="cmp-row"><span class="cmp-mark">{mark}</span>'
            f'<div><b>{_esc(pt.label)}:</b> {_esc(pt.detail)}</div></div>'
            for pt in points
        )

    pb_icons = [
        f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="{p["glow_text"]}" stroke-width="2.2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>',
        f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="{p["highlight_light"]}" stroke-width="2.2"><circle cx="12" cy="12" r="9"/><path d="M2 12h20M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/></svg>',
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    ]
    bullet_cls = ["", "amber", "slate"]
    playbook_html = "".join(
        f'<div class="pb-card">'
        f'<div class="pb-head"><div class="pb-ico">{pb_icons[idx]}</div>'
        f'<span class="pb-title">{_esc(col.title)}</span></div>'
        f'<div class="pb-items">'
        + "".join(
            f'<div class="pb-item"><span class="pb-bullet {bullet_cls[idx]}"></span>'
            f'<div><b>{_esc(item.label)}</b>{_esc(item.detail)}</div></div>'
            for item in col.items
        )
        + "</div></div>"
        for idx, col in enumerate(spec.playbook_columns)
    )

    pills_html = "".join(
        f'<div class="mpill"><span class="dot{" amber" if i == 1 else ""}"></span>{_esc(pill)}</div>'
        for i, pill in enumerate(spec.meta_pills)
    )

    left_nodes = spec.topology_left
    right_nodes = spec.topology_right

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: #f5f7fa;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    color: #0f172a;
  }}
  .canvas {{ width: 1080px; height: 1350px; background: #fafbfd; display: flex; flex-direction: column; overflow: hidden; }}
  .top-stripe {{ height: 6px; width: 100%; background: linear-gradient(90deg, {p["accent_dark"]} 0%, {p["accent_bright"]} 55%, {p["highlight"]} 100%); }}
  .masthead {{ display: flex; align-items: center; justify-content: space-between; padding: 20px 46px 16px; border-bottom: 1.5px solid #e2e8f0; background: #fff; }}
  .brand-left {{ display: flex; align-items: center; gap: 12px; }}
  .brand-mark {{ width: 34px; height: 34px; border-radius: 8px; background: #0b1220; display: flex; align-items: center; justify-content: center; }}
  .brand-name {{ font-size: 14px; font-weight: 800; letter-spacing: 1.3px; text-transform: uppercase; color: #0b1220; line-height: 1.1; }}
  .brand-sub {{ font-size: 10.5px; font-weight: 600; letter-spacing: 0.7px; color: {p["accent"]}; text-transform: uppercase; margin-top: 2px; }}
  .masthead-right {{ display: flex; align-items: center; gap: 12px; }}
  .cat-chip {{ background: {p["accent_soft"]}; border: 1px solid {p["accent_border"]}; color: {p["accent_dark"]}; font-size: 10.5px; font-weight: 800; letter-spacing: 0.7px; padding: 6px 12px; border-radius: 6px; text-transform: uppercase; max-width: 390px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .issue-tag {{ font-size: 11px; font-weight: 700; color: #64748b; }}
  .body {{ flex: 1; padding: 28px 46px 26px; display: flex; flex-direction: column; gap: 20px; }}
  .intro-grid {{ display: grid; grid-template-columns: 1.30fr 0.94fr; gap: 26px; align-items: stretch; }}
  .intro-left {{ display: flex; flex-direction: column; justify-content: center; }}
  .kicker {{ display: inline-flex; align-items: center; gap: 7px; font-size: 11.5px; font-weight: 800; letter-spacing: 1.3px; color: {p["highlight_dark"]}; text-transform: uppercase; margin-bottom: 12px; }}
  .kicker::before {{ content: ""; width: 22px; height: 2.5px; background: {p["highlight"]}; border-radius: 2px; }}
  .title {{ font-family: Georgia, "Iowan Old Style", "DejaVu Serif", "Liberation Serif", serif; font-size: 52px; font-weight: 700; line-height: 1.04; letter-spacing: -1.2px; color: #0b1220; margin-bottom: 14px; }}
  .title span {{ color: {p["accent"]}; }}
  .lead {{ font-size: 16px; line-height: 1.5; color: #475569; margin-bottom: 18px; max-width: 520px; }}
  .meta-pills {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .mpill {{ display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 999px; background: #fff; border: 1px solid #cbd5e1; font-size: 11.5px; font-weight: 700; color: #1e293b; }}
  .mpill .dot {{ width: 7px; height: 7px; border-radius: 50%; background: {p["accent_bright"]}; }}
  .mpill .dot.amber {{ background: {p["highlight"]}; }}
  .blueprint-card {{ background: radial-gradient(280px 180px at 50% 42%, {p["glow"]}, transparent 72%), linear-gradient(160deg, #0b1220 0%, #111c33 100%); border-radius: 16px; padding: 16px 18px 14px; border: 1px solid #1e293b; display: flex; flex-direction: column; justify-content: space-between; position: relative; overflow: hidden; }}
  .bp-grid-bg {{ position: absolute; inset: 0; background-image: linear-gradient(rgba(148,163,184,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.08) 1px, transparent 1px); background-size: 22px 22px; pointer-events: none; }}
  .bp-header {{ position: relative; z-index: 2; display: flex; justify-content: space-between; align-items: center; font-size: 9.8px; font-weight: 700; letter-spacing: 1px; color: #94a3b8; text-transform: uppercase; }}
  .bp-live {{ color: {p["glow_text"]}; display: flex; align-items: center; gap: 5px; }}
  .bp-live::before {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: {p["accent_bright"]}; }}
  .bp-svg {{ position: relative; z-index: 2; width: 100%; height: 196px; }}
  .bp-caption {{ position: relative; z-index: 2; border-top: 1px solid rgba(148,163,184,0.2); padding-top: 9px; display: flex; justify-content: space-between; font-size: 10.5px; color: #cbd5e1; font-weight: 600; }}
  .section-bar {{ display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }}
  .section-num {{ background: #0b1220; color: {p["glow_text"]}; font-size: 10.5px; font-weight: 800; letter-spacing: 0.8px; padding: 4px 8px; border-radius: 5px; }}
  .section-title {{ font-size: 13.5px; font-weight: 800; letter-spacing: 0.7px; color: #0b1220; text-transform: uppercase; }}
  .section-line {{ flex: 1; height: 1px; background: #dbe3ee; }}
  .arch-box {{ background: #fff; border: 1.5px solid #e2e8f0; border-radius: 16px; padding: 20px 22px 18px; background-image: radial-gradient(#e2e8f0 1px, transparent 1px); background-size: 20px 20px; }}
  .pipeline-row {{ display: grid; grid-template-columns: 1fr 30px 1fr 30px 1fr 30px 1fr; align-items: center; gap: 4px; }}
  .p-node {{ background: #fff; border: 1.5px solid #cbd5e1; border-top: 4px solid {p["accent"]}; border-radius: 12px; padding: 14px 12px 13px; box-shadow: 0 4px 14px rgba(15,23,42,0.04); height: 164px; display: flex; flex-direction: column; justify-content: space-between; }}
  .p-node.amber {{ border-top-color: {p["highlight"]}; }}
  .p-node.slate {{ border-top-color: #0b1220; }}
  .p-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }}
  .p-index {{ font-size: 10.5px; font-weight: 800; color: {p["accent"]}; letter-spacing: 0.6px; }}
  .p-node.amber .p-index {{ color: {p["highlight_dark"]}; }}
  .p-node.slate .p-index {{ color: #334155; }}
  .p-ico {{ width: 28px; height: 28px; border-radius: 7px; background: {p["accent_soft"]}; display: flex; align-items: center; justify-content: center; }}
  .p-node.amber .p-ico {{ background: {p["highlight_soft"]}; }}
  .p-node.slate .p-ico {{ background: #f1f5f9; }}
  .p-title {{ font-size: 13.5px; font-weight: 800; color: #0b1220; margin-bottom: 4px; line-height: 1.2; }}
  .p-desc {{ font-size: 11.8px; line-height: 1.38; color: #334155; }}
  .p-tag {{ margin-top: 8px; font-family: ui-monospace, SFMono-Regular, Menlo, "DejaVu Sans Mono", monospace; font-size: 10.2px; font-weight: 700; color: {p["accent_dark"]}; background: {p["accent_soft"]}; border: 1px solid {p["accent_border"]}; padding: 3px 7px; border-radius: 5px; display: inline-block; width: fit-content; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .p-node.amber .p-tag {{ color: {p["highlight_dark"]}; background: {p["highlight_soft"]}; border-color: {p["highlight_border"]}; }}
  .p-node.slate .p-tag {{ color: #334155; background: #f1f5f9; border-color: #cbd5e1; }}
  .p-arrow {{ display: flex; align-items: center; justify-content: center; }}
  .compare-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
  .cmp-card {{ border-radius: 15px; padding: 18px 20px; border: 1.5px solid #e2e8f0; }}
  .cmp-card.before {{ background: #fff7f7; border-color: #fecaca; }}
  .cmp-card.after {{ background: {p["accent_soft"]}; border-color: {p["accent_border"]}; }}
  .cmp-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; gap: 8px; }}
  .cmp-title {{ font-size: 12.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; }}
  .before .cmp-title {{ color: #b91c1c; }}
  .after .cmp-title {{ color: {p["accent_dark"]}; }}
  .cmp-badge {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10.5px; font-weight: 800; padding: 4px 9px; border-radius: 6px; white-space: nowrap; }}
  .before .cmp-badge {{ background: #fee2e2; color: #991b1b; }}
  .after .cmp-badge {{ background: {p["accent_border"]}; color: {p["accent_chip_text"]}; }}
  .cmp-list {{ display: flex; flex-direction: column; gap: 9px; }}
  .cmp-row {{ display: flex; align-items: flex-start; gap: 10px; font-size: 12.5px; line-height: 1.38; color: #334155; }}
  .cmp-row b {{ color: #0f172a; }}
  .cmp-mark {{ width: 19px; height: 19px; border-radius: 50%; font-size: 11px; font-weight: 900; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 1px; }}
  .before .cmp-mark {{ background: #fecaca; color: #991b1b; }}
  .after .cmp-mark {{ background: {p["accent_border"]}; color: {p["accent_dark"]}; }}
  .playbook-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
  .pb-card {{ background: #fff; border: 1.5px solid #e2e8f0; border-radius: 15px; padding: 17px 18px; display: flex; flex-direction: column; gap: 11px; }}
  .pb-head {{ display: flex; align-items: center; gap: 9px; padding-bottom: 9px; border-bottom: 1px solid #eef2f7; }}
  .pb-ico {{ width: 28px; height: 28px; border-radius: 8px; background: #0b1220; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .pb-title {{ font-size: 11.8px; font-weight: 800; letter-spacing: 0.5px; color: #0b1220; text-transform: uppercase; }}
  .pb-items {{ display: flex; flex-direction: column; gap: 10px; }}
  .pb-item {{ display: flex; align-items: flex-start; gap: 8px; font-size: 12.2px; line-height: 1.36; color: #334155; }}
  .pb-item b {{ color: #0f172a; display: block; font-size: 12.4px; margin-bottom: 1px; }}
  .pb-bullet {{ width: 6px; height: 6px; border-radius: 2px; background: {p["accent_bright"]}; flex-shrink: 0; margin-top: 5px; }}
  .pb-bullet.amber {{ background: {p["highlight"]}; }}
  .pb-bullet.slate {{ background: #0b1220; }}
  .takeaway-bar {{ background: #0b1220; border-radius: 15px; padding: 18px 24px; display: flex; align-items: center; justify-content: space-between; gap: 20px; border-left: 6px solid {p["accent_bright"]}; margin-top: auto; }}
  .tk-left {{ max-width: 690px; }}
  .tk-label {{ font-size: 10.5px; font-weight: 800; letter-spacing: 1.3px; color: {p["glow_text"]}; text-transform: uppercase; margin-bottom: 5px; }}
  .tk-text {{ font-size: 15.5px; line-height: 1.4; font-weight: 600; color: #f8fafc; }}
  .tk-right {{ text-align: right; flex-shrink: 0; border-left: 1px solid rgba(148,163,184,0.25); padding-left: 20px; }}
  .tk-brand {{ font-size: 13px; font-weight: 800; color: #fff; }}
  .tk-author {{ font-size: 11.5px; color: #94a3b8; margin-top: 3px; }}
  .tk-save {{ display: inline-block; margin-top: 8px; padding: 4px 10px; border-radius: 999px; background: rgba(245,158,11,0.16); border: 1px solid rgba(245,158,11,0.45); color: #fcd34d; font-size: 10px; font-weight: 700; letter-spacing: 0.6px; text-transform: uppercase; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="top-stripe"></div>
  <header class="masthead">
    <div class="brand-left">
      <div class="brand-mark">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{p["glow_text"]}" stroke-width="2.2">
          <path d="M12 2L2 7l10 5 10-5-10-5z"/>
          <path d="M2 17l10 5 10-5"/>
          <path d="M2 12l10 5 10-5"/>
        </svg>
      </div>
      <div>
        <div class="brand-name">AI Engineering Digest</div>
        <div class="brand-sub">Field Guide &bull; Architecture Series</div>
      </div>
    </div>
    <div class="masthead-right">
      <span class="cat-chip">{_esc(category_name)}</span>
      <span class="issue-tag">Curated by Md Aman Alam</span>
    </div>
  </header>

  <main class="body">
    <section class="intro-grid">
      <div class="intro-left">
        <div class="kicker">{_esc(spec.kicker)}</div>
        <h1 class="title">{_esc(spec.title_main)} <span>{_esc(spec.title_accent)}</span></h1>
        <p class="lead">{_esc(spec.lead)}</p>
        <div class="meta-pills">{pills_html}</div>
      </div>

      <div class="blueprint-card">
        <div class="bp-grid-bg"></div>
        <div class="bp-header">
          <span>FIG 01 &mdash; {_esc(spec.topology_title)}</span>
          <span class="bp-live">{_esc(spec.topology_badge)}</span>
        </div>
        <svg class="bp-svg" viewBox="0 0 360 196" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="4" y="22" width="106" height="36" rx="8" fill="#172540" stroke="#475569" stroke-width="1.4"/>
          <text x="57" y="44" text-anchor="middle" fill="#e2e8f0" font-size="9.8" font-weight="700">{_esc(left_nodes[0][:16])}</text>
          <rect x="4" y="79" width="106" height="36" rx="8" fill="#172540" stroke="#475569" stroke-width="1.4"/>
          <text x="57" y="101" text-anchor="middle" fill="#e2e8f0" font-size="9.8" font-weight="700">{_esc(left_nodes[1][:16])}</text>
          <rect x="4" y="136" width="106" height="36" rx="8" fill="#172540" stroke="#475569" stroke-width="1.4"/>
          <text x="57" y="158" text-anchor="middle" fill="#e2e8f0" font-size="9.8" font-weight="700">{_esc(left_nodes[2][:16])}</text>

          <path d="M110 40 C128 40, 128 97, 142 97" stroke="{p["accent_bright"]}" stroke-width="2"/>
          <path d="M110 97 L142 97" stroke="{p["accent_bright"]}" stroke-width="2"/>
          <path d="M110 154 C128 154, 128 97, 142 97" stroke="{p["accent_bright"]}" stroke-width="2"/>

          <rect x="142" y="46" width="76" height="102" rx="12" fill="{p["glow"]}" stroke="{p["glow_text"]}" stroke-width="2.2"/>
          <text x="180" y="92" text-anchor="middle" fill="{p["glow_text"]}" font-size="14" font-weight="900">{_esc(spec.topology_center[:8])}</text>
          <text x="180" y="110" text-anchor="middle" fill="#cbd5e1" font-size="8.2" font-weight="700">{_esc(spec.topology_center_sub[:14])}</text>
          <circle cx="142" cy="97" r="4" fill="{p["glow_text"]}"/>
          <circle cx="218" cy="97" r="4" fill="{p["highlight_light"]}"/>

          <path d="M218 97 C234 97, 234 40, 250 40" stroke="{p["highlight"]}" stroke-width="2"/>
          <path d="M218 97 L250 97" stroke="{p["highlight"]}" stroke-width="2"/>
          <path d="M218 97 C234 97, 234 154, 250 154" stroke="{p["highlight"]}" stroke-width="2"/>

          <rect x="250" y="22" width="106" height="36" rx="8" fill="#1e293b" stroke="{p["highlight"]}" stroke-opacity="0.72" stroke-width="1.4"/>
          <text x="303" y="44" text-anchor="middle" fill="#fef3c7" font-size="9.8" font-weight="700">{_esc(right_nodes[0][:16])}</text>
          <rect x="250" y="79" width="106" height="36" rx="8" fill="#1e293b" stroke="{p["highlight"]}" stroke-opacity="0.72" stroke-width="1.4"/>
          <text x="303" y="101" text-anchor="middle" fill="#fef3c7" font-size="9.8" font-weight="700">{_esc(right_nodes[1][:16])}</text>
          <rect x="250" y="136" width="106" height="36" rx="8" fill="#1e293b" stroke="{p["highlight"]}" stroke-opacity="0.72" stroke-width="1.4"/>
          <text x="303" y="158" text-anchor="middle" fill="#fef3c7" font-size="9.8" font-weight="700">{_esc(right_nodes[2][:16])}</text>
        </svg>
        <div class="bp-caption">
          <span>{_esc(spec.topology_footer_left)}</span>
          <span style="color:{p["glow_text"]};">{_esc(spec.topology_footer_right)}</span>
        </div>
      </div>
    </section>

    <section>
      <div class="section-bar">
        <span class="section-num">01</span>
        <span class="section-title">{_esc(spec.flow_heading)}</span>
        <span class="section-line"></span>
      </div>
      <div class="arch-box">
        <div class="pipeline-row">{"".join(flow_parts)}</div>
      </div>
    </section>

    <section>
      <div class="section-bar">
        <span class="section-num">02</span>
        <span class="section-title">{_esc(spec.compare_heading)}</span>
        <span class="section-line"></span>
      </div>
      <div class="compare-grid">
        <div class="cmp-card before">
          <div class="cmp-head">
            <span class="cmp-title">{_esc(spec.before_title)}</span>
            <span class="cmp-badge">{_esc(spec.before_badge)}</span>
          </div>
          <div class="cmp-list">{_cmp_rows(spec.before_points, "&times;")}</div>
        </div>
        <div class="cmp-card after">
          <div class="cmp-head">
            <span class="cmp-title">{_esc(spec.after_title)}</span>
            <span class="cmp-badge">{_esc(spec.after_badge)}</span>
          </div>
          <div class="cmp-list">{_cmp_rows(spec.after_points, "&#10003;")}</div>
        </div>
      </div>
    </section>

    <section>
      <div class="section-bar">
        <span class="section-num">03</span>
        <span class="section-title">{_esc(spec.playbook_heading)}</span>
        <span class="section-line"></span>
      </div>
      <div class="playbook-grid">{playbook_html}</div>
    </section>

    <footer class="takeaway-bar">
      <div class="tk-left">
        <div class="tk-label">Key Takeaway</div>
        <div class="tk-text">{_esc(spec.key_takeaway)}</div>
      </div>
      <div class="tk-right">
        <div class="tk-brand">AI Engineering Digest</div>
        <div class="tk-author">Curated by Md Aman Alam</div>
        <div class="tk-save">Save for later &bull; Mon/Wed/Fri</div>
      </div>
    </footer>
  </main>
</div>
</body>
</html>"""


def _render_html_to_png(html_content: str) -> bytes:
    """Render HTML string to a 2x Retina 1080x1350 PNG using Playwright (or local Chrome)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        html_file = Path(tmpdir) / "card.html"
        png_file = Path(tmpdir) / "card.png"
        html_file.write_text(html_content, encoding="utf-8")

        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
                page = context.new_page()
                page.goto(f"file://{html_file.resolve()}", wait_until="load")
                page.screenshot(path=str(png_file), full_page=False)
                browser.close()
            return png_file.read_bytes()
        except ImportError:
            chrome = Path(MAC_CHROME)
            if not chrome.exists():
                chrome_bin = shutil.which("google-chrome") or shutil.which("chromium")
                if not chrome_bin:
                    raise RuntimeError("Neither Playwright nor Chrome/Chromium is available to render infographics.")
                chrome = Path(chrome_bin)
            subprocess.run(
                [
                    str(chrome),
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--force-device-scale-factor=2",
                    "--window-size=1080,1350",
                    f"--screenshot={png_file}",
                    f"file://{html_file.resolve()}",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=30,
            )
            return png_file.read_bytes()


class InfographicGenerator:
    """Generates original branded HTML/CSS editorial blueprint infographics as PNG bytes."""

    def __init__(self, router: LLMRouter | None = None) -> None:
        self.router = router or LLMRouter()

    def build_spec(self, category_name: str, draft: LinkedInPostDraft, post_text: str) -> InfographicSpec:
        """Ask the LLM to structure the post into concise infographic JSON fields."""
        user_prompt = (
            f"Category: {category_name}\n"
            f"Hook: {draft.hook}\n\n"
            f"Post:\n{post_text[:1800]}\n\n"
            "Generate the InfographicSpec JSON summarizing this exact post."
        )
        spec, provider = self.router.generate_structured(
            system_prompt=INFOGRAPHIC_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=InfographicSpec,
            temperature=0.3,
        )
        logger.info("Generated InfographicSpec via %s for category='%s'", provider, category_name)
        return spec

    def render(self, category_name: str, draft: LinkedInPostDraft, post_text: str) -> tuple[bytes, str, str]:
        """Return (png_bytes, filename, 'image/png') for the original editorial infographic."""
        spec = self.build_spec(category_name, draft, post_text)
        html_doc = render_infographic_html(category_name, spec)
        png_bytes = _render_html_to_png(html_doc)
        logger.info("Rendered original infographic PNG (%d bytes) for '%s'", len(png_bytes), category_name)
        return png_bytes, "editorial-infographic.png", "image/png"
