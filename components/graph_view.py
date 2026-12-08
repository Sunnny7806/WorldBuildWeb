import os
import streamlit as st
import streamlit.components.v1 as components
from utils.constants import BASE_DIR
from utils.theme import THEME_PALETTES, get_theme_mode

_graphComponent = components.declare_component(
    "graph_component",
    path=os.path.join(BASE_DIR, "components", "graph_component"),
)


def interactiveUniverseGraph(
    graph_data: dict,
    is_dm: bool = False,
    focus_id: str = "",
    height: int = 680,
    key: str = "universe_graph",
) -> dict | None:
    """
    Evrendeki tüm düğüm ve bağları çevrimdışı HTML5 Canvas ile çizer.
    Düğüm sürükleme, yakınlaştırma, tek tık önizleme ve çift tık/butonla sayfa geçişi sunar.
    """
    last_key = f"{key}_last_ts"
    theme_mode = get_theme_mode()
    palette = THEME_PALETTES[theme_mode]

    result = _graphComponent(
        graph=graph_data,
        theme=palette,
        theme_mode=theme_mode,
        is_dm=bool(is_dm),
        focus_id=focus_id or "",
        height=int(height),
        key=key,
        default=None,
    )

    if not result or result.get("ts") == st.session_state.get(last_key):
        return None
    st.session_state[last_key] = result["ts"]

    if result.get("action") == "goto" and result.get("target"):
        return {
            "kind": result.get("kind", "entity"),
            "target": result.get("target", ""),
            "sid": result.get("sid", ""),
        }
    return None
