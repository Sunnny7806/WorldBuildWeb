import html
import streamlit as st

# Sıcak Parşömen ve Gece (Siyah-Mor-Gri) temaları, varlık türü renk tonları ve RPG SVG rozetleri.

DEFAULT_META = {
    "label": "Kayıt",
    "accent": "#6E5A47",
    "tint": "rgba(110, 90, 71, 0.12)",
    "sidebar_tint": "rgba(110, 90, 71, 0.14)",
    "border": "rgba(110, 90, 71, 0.30)",
    "dark_accent": "#A78BFA",
    "dark_tint": "rgba(167, 139, 250, 0.14)",
    "dark_sidebar_tint": "rgba(167, 139, 250, 0.15)",
    "dark_border": "rgba(167, 139, 250, 0.34)",
    "svg": '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
}

TYPE_META = {
    "player": {
        "label": "Oyuncu",
        "accent": "#B07D2B",
        "tint": "rgba(176, 125, 43, 0.12)",
        "sidebar_tint": "rgba(176, 125, 43, 0.18)",
        "border": "rgba(176, 125, 43, 0.36)",
        "dark_accent": "#FBBF24",
        "dark_tint": "rgba(251, 191, 36, 0.15)",
        "dark_sidebar_tint": "rgba(251, 191, 36, 0.17)",
        "dark_border": "rgba(251, 191, 36, 0.36)",
        "svg": '<polygon points="12 2 15.1 8.3 22 9.3 17 14.1 18.2 21 12 17.7 5.8 21 7 14.1 2 9.3 8.9 8.3 12 2"/>',
    },
    "character": {
        "label": "NPC",
        "accent": "#8B2E26",
        "tint": "rgba(139, 46, 38, 0.10)",
        "sidebar_tint": "rgba(139, 46, 38, 0.14)",
        "border": "rgba(139, 46, 38, 0.30)",
        "dark_accent": "#F87171",
        "dark_tint": "rgba(248, 113, 113, 0.14)",
        "dark_sidebar_tint": "rgba(248, 113, 113, 0.16)",
        "dark_border": "rgba(248, 113, 113, 0.34)",
        "svg": '<circle cx="12" cy="8" r="4"/><path d="M5 20a7 7 0 0 1 14 0"/>',
    },
    "location": {
        "label": "Şehir",
        "accent": "#447254",
        "tint": "rgba(68, 114, 84, 0.11)",
        "sidebar_tint": "rgba(68, 114, 84, 0.16)",
        "border": "rgba(68, 114, 84, 0.32)",
        "dark_accent": "#34D399",
        "dark_tint": "rgba(52, 211, 153, 0.14)",
        "dark_sidebar_tint": "rgba(52, 211, 153, 0.16)",
        "dark_border": "rgba(52, 211, 153, 0.34)",
        "svg": '<path d="M4 21V9l4-3 4 3 4-3 4 3v12H4z"/><path d="M10 21v-5h4v5"/>',
    },
    "district": {
        "label": "Mekan",
        "accent": "#9A5B25",
        "tint": "rgba(154, 91, 37, 0.11)",
        "sidebar_tint": "rgba(154, 91, 37, 0.16)",
        "border": "rgba(154, 91, 37, 0.32)",
        "dark_accent": "#FB923C",
        "dark_tint": "rgba(251, 146, 60, 0.14)",
        "dark_sidebar_tint": "rgba(251, 146, 60, 0.16)",
        "dark_border": "rgba(251, 146, 60, 0.34)",
        "svg": '<path d="M3 10l9-6 9 6"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    },
    "faction": {
        "label": "Lonca",
        "accent": "#6D4896",
        "tint": "rgba(109, 72, 150, 0.11)",
        "sidebar_tint": "rgba(109, 72, 150, 0.16)",
        "border": "rgba(109, 72, 150, 0.32)",
        "dark_accent": "#C084FC",
        "dark_tint": "rgba(192, 132, 252, 0.16)",
        "dark_sidebar_tint": "rgba(192, 132, 252, 0.19)",
        "dark_border": "rgba(192, 132, 252, 0.38)",
        "svg": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6l7-3z"/>',
    },
    "item": {
        "label": "Eşya",
        "accent": "#2D767F",
        "tint": "rgba(45, 118, 127, 0.11)",
        "sidebar_tint": "rgba(45, 118, 127, 0.16)",
        "border": "rgba(45, 118, 127, 0.32)",
        "dark_accent": "#2DD4BF",
        "dark_tint": "rgba(45, 212, 191, 0.14)",
        "dark_sidebar_tint": "rgba(45, 212, 191, 0.16)",
        "dark_border": "rgba(45, 212, 191, 0.34)",
        "svg": '<polygon points="6 3 18 3 22 9 12 21 2 9"/><path d="M2 9h20"/>',
    },
    "god": {
        "label": "Tanrı",
        "accent": "#B8860B",
        "tint": "rgba(184, 134, 11, 0.12)",
        "sidebar_tint": "rgba(184, 134, 11, 0.17)",
        "border": "rgba(184, 134, 11, 0.34)",
        "dark_accent": "#FACC15",
        "dark_tint": "rgba(250, 204, 21, 0.14)",
        "dark_sidebar_tint": "rgba(250, 204, 21, 0.16)",
        "dark_border": "rgba(250, 204, 21, 0.34)",
        "svg": '<polygon points="13 2 4 14 11 14 10 22 20 10 13 10 13 2"/>',
    },
    "lore": {
        "label": "Lore",
        "accent": "#6E5A47",
        "tint": "rgba(110, 90, 71, 0.10)",
        "sidebar_tint": "rgba(110, 90, 71, 0.14)",
        "border": "rgba(110, 90, 71, 0.30)",
        "dark_accent": "#94A3B8",
        "dark_tint": "rgba(148, 163, 184, 0.14)",
        "dark_sidebar_tint": "rgba(148, 163, 184, 0.16)",
        "dark_border": "rgba(148, 163, 184, 0.32)",
        "svg": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    },
    "monster": {
        "label": "Canavar",
        "accent": "#881D1D",
        "tint": "rgba(136, 29, 29, 0.12)",
        "sidebar_tint": "rgba(136, 29, 29, 0.17)",
        "border": "rgba(136, 29, 29, 0.34)",
        "dark_accent": "#FB7185",
        "dark_tint": "rgba(251, 113, 133, 0.15)",
        "dark_sidebar_tint": "rgba(251, 113, 133, 0.18)",
        "dark_border": "rgba(251, 113, 133, 0.36)",
        "svg": '<circle cx="12" cy="10" r="6"/><path d="M9 16v3h6v-3"/><circle cx="10" cy="10" r="1"/><circle cx="14" cy="10" r="1"/>',
    },
}

PAGE_META = {
    "home": {
        "label": "Evren Atlası",
        "accent": "#8B2E26",
        "tint": "rgba(139, 46, 38, 0.09)",
        "border": "rgba(139, 46, 38, 0.28)",
        "dark_accent": "#A78BFA",
        "dark_tint": "rgba(139, 92, 246, 0.16)",
        "dark_border": "rgba(167, 139, 250, 0.36)",
        "svg": '<circle cx="12" cy="12" r="9"/><polygon points="15 9 10 10 9 15 14 14 15 9"/>',
    },
    "sessions": {
        "label": "Günlük",
        "accent": "#6E5A47",
        "tint": "rgba(110, 90, 71, 0.10)",
        "border": "rgba(110, 90, 71, 0.28)",
        "dark_accent": "#C084FC",
        "dark_tint": "rgba(192, 132, 252, 0.15)",
        "dark_border": "rgba(192, 132, 252, 0.35)",
        "svg": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M8 7h8M8 11h6"/>',
    },
    "soundboard": {
        "label": "Ses Masası",
        "accent": "#8B2E26",
        "tint": "rgba(139, 46, 38, 0.09)",
        "border": "rgba(139, 46, 38, 0.28)",
        "dark_accent": "#A78BFA",
        "dark_tint": "rgba(139, 92, 246, 0.16)",
        "dark_border": "rgba(167, 139, 250, 0.36)",
        "svg": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    },
}

THEME_PALETTES = {
    "parchment": {
        "bg_app": "radial-gradient(circle at top left, #FBF6EC 0%, #F6EFE2 55%, #EDE1CB 100%)",
        "bg_sidebar": "#EFE4CE",
        "bg_surface": "#FAF5EA",
        "bg_surface_hover": "#EADCC4",
        "bg_input": "#FFFDF8",
        "bg_header": "rgba(246, 239, 226, 0.88)",
        "bg_topbar": "rgba(239, 228, 206, 0.88)",
        "text_main": "#2B2118",
        "text_muted": "#6E5A47",
        "border_main": "#D6C3A5",
        "border_sidebar": "#D2BE9D",
        "accent": "#8B2E26",
        "accent_hover": "#74241D",
        "accent_text": "#FAF5EA",
        "accent_soft": "rgba(139, 46, 38, 0.10)",
        "link": "#8B2E26",
        "link_hover": "#6B1F19",
        "shadow": "rgba(43, 33, 24, 0.06)",
    },
    "dark": {
        "bg_app": "radial-gradient(circle at top left, #171422 0%, #0E0D14 55%, #08070C 100%)",
        "bg_sidebar": "#13111C",
        "bg_surface": "#1C1927",
        "bg_surface_hover": "#272337",
        "bg_input": "#15131E",
        "bg_header": "rgba(14, 13, 20, 0.88)",
        "bg_topbar": "rgba(26, 23, 38, 0.92)",
        "text_main": "#ECE8F6",
        "text_muted": "#9E97B3",
        "border_main": "#332E47",
        "border_sidebar": "#29243A",
        "accent": "#8B5CF6",
        "accent_hover": "#7C3AED",
        "accent_text": "#FAF8FF",
        "accent_soft": "rgba(139, 92, 246, 0.20)",
        "link": "#C4B5FD",
        "link_hover": "#DDD6FE",
        "shadow": "rgba(0, 0, 0, 0.35)",
    },
}


def get_theme_mode() -> str:
    """Geçerli tema modunu ('parchment' veya 'dark') döner."""
    mode = st.session_state.get("theme_mode", "parchment")
    return mode if mode in THEME_PALETTES else "parchment"


def _resolve_meta_colors(meta: dict, theme_mode: str) -> tuple[str, str, str]:
    """Tema moduna uygun vurgu, arkaplan tonu ve sınır renklerini döner."""
    if theme_mode == "dark":
        return (
            meta.get("dark_accent", meta["accent"]),
            meta.get("dark_tint", meta["tint"]),
            meta.get("dark_border", meta["border"]),
        )
    return meta["accent"], meta["tint"], meta["border"]


def _build_sidebar_card_css(theme_mode: str) -> str:
    """Sol menüdeki her kart türü için görünür sol şerit ve yumuşak renk tonu CSS'i üretir."""
    rules = []
    for type_key, meta in TYPE_META.items():
        if theme_mode == "dark":
            accent = meta["dark_accent"]
            tint = meta["dark_sidebar_tint"]
            border = meta["dark_border"]
        else:
            accent = meta["accent"]
            tint = meta["sidebar_tint"]
            border = meta["border"]

        sel = f'section[data-testid="stSidebar"] [class*="st-key-sb_card_{type_key}_"] button'
        rules.append(
            f"{sel} {{"
            f"background-color: {tint} !important;"
            f"border: 1px solid {border} !important;"
            f"border-left: 5px solid {accent} !important;"
            f"}}"
            f"{sel} span[data-testid=\"stIconMaterial\"] {{"
            f"color: {accent} !important;"
            f"}}"
            f"{sel}:hover {{"
            f"border-color: {accent} !important;"
            f"box-shadow: 0 2px 8px var(--rpg-shadow);"
            f"transform: translateX(2px);"
            f"}}"
        )
    return "\n".join(rules)


def _build_dark_overrides_css(p: dict) -> str:
    """config.toml base='light' üstüne Gece (Siyah-Mor-Gri) widget renklerini uygular."""
    return f"""
.stApp, .stApp p, .stApp li, .stApp label,
div[data-testid="stMarkdownContainer"],
div[data-testid="stWidgetLabel"] p {{
    color: {p["text_main"]} !important;
}}
div[data-testid="stCaptionContainer"], div[data-testid="stCaptionContainer"] p, small {{
    color: {p["text_muted"]} !important;
}}
/* Etkileşimli tüm ikincil/üçüncül butonlar ve popover butonları */
button[data-testid^="stBaseButton-secondary"],
button[data-testid^="stBaseButton-tertiary"],
div[data-testid="stPopover"] button,
div[data-testid="stLinkButton"] a,
div[data-testid="stFileUploaderDropzone"] button,
div[data-testid="stNumberInput"] button {{
    background-color: {p["bg_surface"]} !important;
    border-color: {p["border_main"]} !important;
    color: {p["text_main"]} !important;
}}
button[data-testid^="stBaseButton-secondary"]:hover,
button[data-testid^="stBaseButton-tertiary"]:hover,
div[data-testid="stPopover"] button:hover,
div[data-testid="stLinkButton"] a:hover,
div[data-testid="stFileUploaderDropzone"] button:hover,
div[data-testid="stNumberInput"] button:hover {{
    background-color: {p["bg_surface_hover"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["text_main"]} !important;
}}
button[data-testid^="stBaseButton-primary"],
button[data-testid^="stBaseButton-primary"] p,
button[data-testid^="stBaseButton-primary"] span {{
    background-color: {p["accent"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["accent_text"]} !important;
}}
button[data-testid^="stBaseButton-primary"]:hover {{
    background-color: {p["accent_hover"]} !important;
    border-color: {p["accent_hover"]} !important;
}}
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="select"] > div,
section[data-testid="stFileUploaderDropzone"] {{
    background-color: {p["bg_input"]} !important;
    border-color: {p["border_main"]} !important;
    color: {p["text_main"]} !important;
}}
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] span {{
    color: {p["text_main"]} !important;
    -webkit-text-fill-color: {p["text_main"]} !important;
}}
div[data-baseweb="popover"], div[data-baseweb="menu"], ul[role="listbox"],
div[data-testid="stPopoverBody"] {{
    background-color: {p["bg_surface"]} !important;
    border: 1px solid {p["border_main"]} !important;
    color: {p["text_main"]} !important;
}}
ul[role="listbox"] li:hover {{
    background-color: {p["bg_surface_hover"]} !important;
}}
div[data-testid="stExpander"] details,
div[data-testid="stExpander"] summary {{
    background-color: {p["bg_surface"]} !important;
    color: {p["text_main"]} !important;
}}
div[data-testid="stExpander"] summary:hover {{
    background-color: {p["bg_surface_hover"]} !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"] {{
    border-color: {p["border_main"]} !important;
    background-color: rgba(28, 25, 39, 0.55);
}}
div[data-testid="stMetricLabel"] p, div[data-testid="stMetricValue"] {{
    color: {p["text_main"]} !important;
}}
button[data-baseweb="tab"] {{
    color: {p["text_muted"]} !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: {p["link"]} !important;
}}
div[data-testid="stAlert"] {{
    background-color: {p["bg_surface"]} !important;
    border: 1px solid {p["border_main"]} !important;
    color: {p["text_main"]} !important;
}}
pre, code {{
    background-color: {p["bg_input"]} !important;
    color: {p["link"]} !important;
}}
hr {{
    border-color: {p["border_main"]} !important;
}}
"""


def build_theme_css(theme_mode: str = "parchment") -> str:
    """Seçilen tema için birleştirilmiş CSS bloğunu üretir."""
    p = THEME_PALETTES.get(theme_mode, THEME_PALETTES["parchment"])
    dark_css = _build_dark_overrides_css(p) if theme_mode == "dark" else ""
    sidebar_card_css = _build_sidebar_card_css(theme_mode)

    return f"""
<style>
:root {{
    --rpg-surface: {p["bg_surface"]};
    --rpg-text: {p["text_main"]};
    --rpg-muted: {p["text_muted"]};
    --rpg-border: {p["border_main"]};
    --rpg-accent: {p["accent"]};
    --rpg-shadow: {p["shadow"]};
}}
.stApp {{
    background: {p["bg_app"]};
    color: {p["text_main"]};
}}
{dark_css}
header[data-testid="stHeader"] {{
    background: {p["bg_header"]};
    backdrop-filter: blur(6px);
}}
h1, h2, h3, .rpg-serif {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif !important;
    color: {p["text_main"]} !important;
    letter-spacing: 0.01em;
}}
section[data-testid="stSidebar"] {{
    background-color: {p["bg_sidebar"]} !important;
    border-right: 1px solid {p["border_sidebar"]};
    box-shadow: 2px 0 12px {p["shadow"]};
}}
/* Üst araç çubuğu */
.st-key-rpg_topbar {{
    background: {p["bg_topbar"]};
    border: 1px solid {p["border_main"]} !important;
    border-radius: 12px !important;
    padding: 8px 12px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 2px 10px {p["shadow"]};
}}
.st-key-rpg_topbar button, .st-key-rpg_topbar a {{
    min-height: 36px !important;
    padding: 4px 10px !important;
    font-size: 13px !important;
}}
/* Genel buton ve sekme stilleri */
button[data-testid^="stBaseButton-secondary"],
button[data-testid^="stBaseButton-tertiary"],
div[data-testid="stPopover"] button,
div[data-testid="stLinkButton"] a {{
    background-color: {p["bg_surface"]} !important;
    border: 1px solid {p["border_main"]} !important;
    color: {p["text_main"]} !important;
    transition: border-color 0.15s ease, background-color 0.15s ease, transform 0.12s ease;
}}
button[data-testid^="stBaseButton-secondary"]:hover,
button[data-testid^="stBaseButton-tertiary"]:hover,
div[data-testid="stPopover"] button:hover,
div[data-testid="stLinkButton"] a:hover {{
    background-color: {p["bg_surface_hover"]} !important;
    border-color: {p["accent"]} !important;
}}
button[data-testid^="stBaseButton-primary"],
button[data-testid^="stBaseButton-primary"] p,
button[data-testid^="stBaseButton-primary"] span {{
    background-color: {p["accent"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["accent_text"]} !important;
}}
button[data-testid^="stBaseButton-primary"]:hover {{
    background-color: {p["accent_hover"]} !important;
}}
/* Sol menü kompakt hap ve kart listesi */
div[data-testid="stPills"] button {{
    padding: 2px 8px !important;
    font-size: 11.5px !important;
    min-height: 25px !important;
    line-height: 1.15 !important;
    background-color: {p["bg_surface"]} !important;
    border: 1px solid {p["border_main"]} !important;
    color: {p["text_main"]} !important;
}}
div[data-testid="stPills"] button[aria-pressed="true"] {{
    background-color: {p["accent_soft"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["accent"]} !important;
    font-weight: 600 !important;
}}
section[data-testid="stSidebar"] div.stButton > button {{
    padding: 5px 10px !important;
    font-size: 13px !important;
    min-height: 34px !important;
    justify-content: flex-start !important;
}}
{sidebar_card_css}
div[data-testid="stExpander"] {{
    background-color: {p["bg_surface"]};
    border: 1px solid {p["border_main"]};
    border-radius: 10px;
    box-shadow: 0 2px 8px {p["shadow"]};
}}
div[data-testid="stMetric"] {{
    background-color: {p["bg_surface"]};
    border-color: {p["border_main"]} !important;
    border-radius: 10px;
    box-shadow: 0 2px 6px {p["shadow"]};
}}
.stMarkdown a {{
    color: {p["link"]} !important;
    font-weight: 500;
    text-decoration: underline dotted {p["accent"]};
    text-underline-offset: 3px;
}}
.stMarkdown a:hover {{
    color: {p["link_hover"]} !important;
    background-color: {p["accent_soft"]};
    border-radius: 3px;
}}
.rpg-banner {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 14px 18px;
    margin: 2px 0 14px 0;
    border-radius: 12px;
    box-shadow: 0 3px 10px var(--rpg-shadow);
}}
.rpg-banner-left {{
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
}}
.rpg-crest {{
    width: 44px;
    height: 44px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: var(--rpg-surface);
}}
.rpg-banner-title {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif;
    font-size: 1.75rem;
    font-weight: 700;
    line-height: 1.15;
    color: var(--rpg-text);
    margin: 0;
}}
.rpg-banner-sub {{
    font-size: 0.88rem;
    color: var(--rpg-muted);
    margin-top: 3px;
}}
.rpg-badges {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
    flex-wrap: wrap;
}}
.rpg-pill {{
    font-size: 0.78rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    background: var(--rpg-surface);
}}
.rpg-secret-pill {{
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 9px;
    border-radius: 999px;
    background: {p["accent_soft"]};
    color: {p["link"]};
    border: 1px solid {p["accent"]};
}}
/* Sakin Evren Seçimi (Welcome Lounge) stilleri */
.rpg-welcome-hero {{
    text-align: center;
    padding: 28px 24px 22px 24px;
    margin: 6px 0 22px 0;
    border-radius: 18px;
    background: {p["bg_surface"]};
    border: 1px solid {p["border_main"]};
    box-shadow: 0 6px 24px {p["shadow"]};
}}
.rpg-welcome-crest {{
    width: 54px;
    height: 54px;
    margin: 0 auto 12px auto;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: {p["accent_soft"]};
    border: 1px solid {p["border_main"]};
}}
.rpg-welcome-title {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif;
    font-size: 2rem;
    font-weight: 700;
    color: {p["text_main"]};
    margin: 0 0 6px 0;
}}
.rpg-welcome-sub {{
    font-size: 0.96rem;
    color: {p["text_muted"]};
    margin: 0;
}}
.rpg-world-info {{
    display: flex;
    align-items: center;
    gap: 14px;
}}
.rpg-world-emblem {{
    width: 44px;
    height: 44px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: {p["accent_soft"]};
    border: 1px solid {p["border_main"]};
}}
.rpg-world-name {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: {p["text_main"]};
    line-height: 1.2;
}}
.rpg-world-meta {{
    font-size: 0.85rem;
    color: {p["text_muted"]};
    margin-top: 2px;
}}
/* Sağ alt köşe ortak zar bildirim balonu (arka arkaya atışta sayaç A<->B anahtarıyla sıfırlanır) */
@keyframes rpgToastCycleA {{
    0%   {{ opacity: 0; transform: translateY(14px) scale(0.96); }}
    8%   {{ opacity: 1; transform: translateY(0) scale(1); }}
    85%  {{ opacity: 1; transform: translateY(0) scale(1); }}
    100% {{ opacity: 0; transform: translateY(8px) scale(0.98); visibility: hidden; }}
}}
@keyframes rpgToastCycleB {{
    0%   {{ opacity: 0; transform: translateY(14px) scale(0.96); }}
    8%   {{ opacity: 1; transform: translateY(0) scale(1); }}
    85%  {{ opacity: 1; transform: translateY(0) scale(1); }}
    100% {{ opacity: 0; transform: translateY(8px) scale(0.98); visibility: hidden; }}
}}
@keyframes rpgNat1Shake {{
    0%, 100% {{ transform: translateX(0); }}
    20% {{ transform: translateX(-6px); }}
    45% {{ transform: translateX(6px); }}
    70% {{ transform: translateX(-4px); }}
}}
.rpg-roll-toast {{
    position: fixed;
    bottom: 22px;
    right: 22px;
    z-index: 99999;
    min-width: 240px;
    max-width: 320px;
    padding: 12px 16px;
    border-radius: 12px;
    background: {p["bg_surface"]};
    color: {p["text_main"]};
    border: 1px solid {p["border_main"]};
    border-left: 5px solid {p["accent"]};
    box-shadow: 0 8px 26px {p["shadow"]};
    pointer-events: none;
    animation: rpgToastCycleA 3.4s ease forwards;
}}
.rpg-roll-toast.rpg-roll-nat20 {{
    border-color: #D97706;
    border-left-color: #D97706;
    box-shadow: 0 0 22px rgba(217, 119, 6, 0.45);
}}
.rpg-roll-toast.rpg-roll-nat1 {{
    border-color: #DC2626;
    border-left-color: #DC2626;
    box-shadow: 0 0 18px rgba(220, 38, 38, 0.35);
}}
.rpg-roll-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    font-size: 0.85rem;
    font-weight: 700;
    color: {p["text_main"]};
}}
.rpg-roll-total {{
    font-family: Georgia, "Palatino Linotype", serif;
    font-size: 1.55rem;
    font-weight: 700;
    color: {p["accent"]};
    line-height: 1.15;
    margin-top: 4px;
}}
.rpg-roll-nat20 .rpg-roll-total {{ color: #D97706; }}
.rpg-roll-nat1 .rpg-roll-total {{
    color: #DC2626;
    display: inline-block;
    animation: rpgNat1Shake 0.36s ease;
}}
.rpg-roll-detail {{
    font-size: 0.78rem;
    color: {p["text_muted"]};
    margin-top: 3px;
}}
/* Zaman Çizelgesi detay başlık rozetleri */
.rpg-tl-badges {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    margin-bottom: 6px;
}}
.rpg-tl-pill {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    background: {p["accent_soft"]};
    color: {p["accent"]};
    border: 1px solid {p["border_main"]};
}}
.rpg-tl-pill-muted {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 600;
    color: {p["text_muted"]};
    border: 1px solid {p["border_main"]};
}}
.rpg-tl-title {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif;
    font-size: 1.14rem;
    font-weight: 700;
    color: {p["text_main"]};
    margin-bottom: 4px;
}}
</style>
"""


def apply_parchment_theme(theme_mode: str | None = None):
    """Aktif temaya göre Parşömen veya Gece Modu CSS katmanını uygular."""
    mode = theme_mode if theme_mode in THEME_PALETTES else get_theme_mode()
    st.markdown(build_theme_css(mode), unsafe_allow_html=True)


def render_theme_toggle_button(key: str):
    """Parşömen ve Gece Modu arasında geçiş yapan ortak buton çizer."""
    theme_mode = get_theme_mode()
    next_mode = "parchment" if theme_mode == "dark" else "dark"
    label = "Parşömen" if theme_mode == "dark" else "Gece Modu"
    icon = ":material/light_mode:" if theme_mode == "dark" else ":material/dark_mode:"
    if st.button(label, icon=icon, key=key, width="stretch"):
        st.session_state["theme_mode"] = next_mode
        if next_mode == "dark":
            st.query_params["theme"] = "dark"
        else:
            st.query_params.pop("theme", None)
        st.rerun()


def get_entity_meta(entity_type: str, is_player: bool = False) -> dict:
    """Varlık türü veya oyuncu durumuna göre rozet ve renk bilgisini döner."""
    key = "player" if is_player else entity_type
    return TYPE_META.get(key, DEFAULT_META)


def _render_banner_html(
    title: str,
    meta: dict,
    subtitle: str = "",
    extra_badge: str = "",
    theme_mode: str | None = None,
) -> str:
    """RPG SVG rozetli başlık kartı için kaçışlı HTML üretir."""
    mode = theme_mode if theme_mode in THEME_PALETTES else get_theme_mode()
    accent, tint, border = _resolve_meta_colors(meta, mode)

    safe_title = html.escape(title)
    safe_label = html.escape(meta["label"])
    svg_el = (
        f'<svg width="24" height="24" viewBox="0 0 24 24" fill="none" '
        f'stroke="{accent}" stroke-width="1.9" stroke-linecap="round" '
        f'stroke-linejoin="round">{meta["svg"]}</svg>'
    )
    sub_html = f'<div class="rpg-banner-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    extra_html = f'<span class="rpg-secret-pill">{html.escape(extra_badge)}</span>' if extra_badge else ""

    return (
        f'<div class="rpg-banner" style="background:{tint};'
        f'border:1px solid {border};border-left:5px solid {accent};">'
        f'<div class="rpg-banner-left">'
        f'<div class="rpg-crest" style="border:1px solid {border};">{svg_el}</div>'
        f'<div><div class="rpg-banner-title">{safe_title}</div>{sub_html}</div>'
        f'</div>'
        f'<div class="rpg-badges">{extra_html}'
        f'<span class="rpg-pill" style="color:{accent};border:1px solid {border};">{safe_label}</span>'
        f'</div></div>'
    )


def render_entity_header(entity, show_aliases: bool = True):
    """Varlık detay sayfasında tür rengi ve SVG rozetli başlık kartını çizer."""
    is_player = bool(getattr(entity, "character", None) and getattr(entity.character, "is_player", False))
    meta = get_entity_meta(entity.entity_type, is_player=is_player)
    subtitle = f"Diğer adları: {entity.aliases}" if (show_aliases and getattr(entity, "aliases", "")) else ""
    extra_badge = "DM Gizli" if getattr(entity, "is_secret", False) else ""
    st.markdown(_render_banner_html(entity.name, meta, subtitle=subtitle, extra_badge=extra_badge), unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str = "", page_key: str = "home"):
    """Genel sayfalar (Ana Sayfa, Günlük vb.) için SVG rozetli başlık çizer."""
    meta = PAGE_META.get(page_key, DEFAULT_META)
    st.markdown(_render_banner_html(title, meta, subtitle=subtitle), unsafe_allow_html=True)


def render_roll_toast(roll: dict, anim_name: str = "rpgToastCycleA"):
    """Son zar sonucunu sağ alt köşede ~3.4 sn görünen kaçışlı HTML bildirimi olarak çizer."""
    cls = "rpg-roll-toast"
    badge = ""
    if roll.get("is_nat20"):
        cls += " rpg-roll-nat20"
        badge = "Nat 20!"
    elif roll.get("is_nat1"):
        cls += " rpg-roll-nat1"
        badge = "Nat 1"

    safe_roller = html.escape(str(roll.get("roller", "Oyuncu")))
    safe_expr = html.escape(str(roll.get("dice_expr", "")))
    rolls_text = ", ".join(map(str, roll.get("rolls", [])))
    badge_html = f"<span>{badge}</span>" if badge else ""
    safe_anim = "rpgToastCycleB" if anim_name == "rpgToastCycleB" else "rpgToastCycleA"

    st.markdown(
        f'<div class="{cls}" style="animation-name:{safe_anim};">'
        f'<div class="rpg-roll-head"><span>{safe_roller}</span>{badge_html}</div>'
        f'<div class="rpg-roll-total">{int(roll.get("total", 0))}</div>'
        f'<div class="rpg-roll-detail">{safe_expr} · [{rolls_text}]</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_timeline_card_header(
    title: str,
    date_label: str = "",
    era: str = "",
    extra_badge: str = "",
):
    """Zaman çizelgesi kartı içinde kaçışlı tarih, dönem rozeti ve başlığı çizer."""
    pills = []
    if date_label:
        pills.append(f'<span class="rpg-tl-pill">{html.escape(date_label)}</span>')
    if era:
        pills.append(f'<span class="rpg-tl-pill-muted">{html.escape(era)}</span>')
    if extra_badge:
        pills.append(f'<span class="rpg-tl-pill-muted">{html.escape(extra_badge)}</span>')
    pills_html = f'<div class="rpg-tl-badges">{"".join(pills)}</div>' if pills else ""
    st.markdown(f'{pills_html}<div class="rpg-tl-title">{html.escape(title)}</div>', unsafe_allow_html=True)
