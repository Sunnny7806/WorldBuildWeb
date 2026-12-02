import os
import re
import streamlit as st
import streamlit.components.v1 as components
from utils.constants import BASE_DIR, LINK_RE
from utils.theme import THEME_PALETTES, get_theme_mode

_timelineComponent = components.declare_component(
    "timeline_view",
    path=os.path.join(BASE_DIR, "components", "timeline_view"),
)

_MD_STRIP_RE = re.compile(r"[#*_`>]+")


def build_short_teaser(explicit_teaser: str, fallback_body: str, max_len: int = 120) -> str:
    """Zaman çizelgesi kutucuğu için tek satırlı temiz bir kısa özet üretir."""
    raw = (explicit_teaser or "").strip() or (fallback_body or "").strip()
    if not raw:
        return ""
    clean = LINK_RE.sub(lambda m: m.group(2) or m.group(1), raw)
    clean = _MD_STRIP_RE.sub("", clean)
    clean = " ".join(clean.split())
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


def interactiveTimeline(items: list[dict], key: str = "universe_timeline") -> dict | None:
    """
    Sağ-sol zig-zag dikey zaman çizelgesini çizer ve tıklanan olay/oturum seçimini döner.
    """
    last_key = f"{key}_last_ts"
    palette = THEME_PALETTES[get_theme_mode()]
    result = _timelineComponent(items=items, theme=palette, key=key, default=None)

    if not result or result.get("ts") == st.session_state.get(last_key):
        return None
    st.session_state[last_key] = result["ts"]

    if result.get("action") == "open" and result.get("kind") and result.get("id"):
        return {"kind": result["kind"], "id": result["id"]}
    return None
