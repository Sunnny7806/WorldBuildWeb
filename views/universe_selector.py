import html
import os
import sqlite3
import streamlit as st
from database import get_engine, set_active_universe
from utils.theme import get_theme_mode, render_theme_toggle_button
from utils.universe import UNIVERSE_DIR, create_universe, list_universes


def _peek_universe_stats(universe_name: str) -> tuple[int, int]:
    """Açılış ekranında evren başına kart ve oturum sayısını hızlıca okur."""
    db_path = os.path.join(UNIVERSE_DIR, universe_name, "wiki.db")
    if not os.path.exists(db_path):
        return 0, 0
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM entities")
        ent_count = int(cur.fetchone()[0] or 0)
        try:
            cur.execute("SELECT COUNT(*) FROM session_logs")
            ses_count = int(cur.fetchone()[0] or 0)
        except sqlite3.Error:
            ses_count = 0
        return ent_count, ses_count
    except sqlite3.Error:
        return 0, 0
    finally:
        if conn is not None:
            conn.close()


def _enter_universe(universe_name: str):
    """Seçilen evreni aktif eder ve ana ekrana yönlendirir."""
    st.session_state["active_universe"] = universe_name
    set_active_universe(universe_name)
    get_engine(universe_name)
    st.query_params.pop("page", None)
    st.query_params["u"] = universe_name
    st.rerun()


def render_universe_selector():
    """Kullanıcının sakin bir atmosferde evren seçtiği veya yeni evren kurduğu açılış ekranı."""
    theme_mode = get_theme_mode()
    accent = "#A78BFA" if theme_mode == "dark" else "#8B2E26"

    _, top_right = st.columns([5.2, 1.1], vertical_alignment="center")
    with top_right:
        render_theme_toggle_button("welcome_theme_toggle")

    _, center, _ = st.columns([0.65, 4.3, 0.65])
    with center:
        hero_svg = (
            f'<svg width="26" height="26" viewBox="0 0 24 24" fill="none" '
            f'stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="12" cy="12" r="9"/>'
            f'<polygon points="15.5 8.5 10 10.5 8.5 15.5 14 13.5 15.5 8.5"/>'
            f'</svg>'
        )
        st.markdown(
            f'<div class="rpg-welcome-hero">'
            f'<div class="rpg-welcome-crest">{hero_svg}</div>'
            f'<div class="rpg-welcome-title">Hikâye Masası</div>'
            f'<p class="rpg-welcome-sub">Hangi dünyanın kapısını aralamak istersin? Haritaların, notların ve kahramanların burada.</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        universes = sorted(list_universes())
        if not universes:
            st.info("Henüz kurulmuş bir evren yok. Aşağıdaki bölümden ilk dünyanı oluşturabilirsin.")
        else:
            for u_name in universes:
                ent_count, ses_count = _peek_universe_stats(u_name)
                meta_text = (
                    f"{ent_count} kayıt · {ses_count} oturum günlüğü"
                    if ent_count or ses_count
                    else "Keşfedilmeyi bekleyen taze bir dünya"
                )
                world_svg = (
                    f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
                    f'stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
                    f'<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
                    f'<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'
                    f'</svg>'
                )
                with st.container(border=True):
                    c1, c2 = st.columns([3.1, 1.15], vertical_alignment="center")
                    c1.markdown(
                        f'<div class="rpg-world-info">'
                        f'<div class="rpg-world-emblem">{world_svg}</div>'
                        f'<div><div class="rpg-world-name">{html.escape(u_name)}</div>'
                        f'<div class="rpg-world-meta">{html.escape(meta_text)}</div></div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    if c2.button("Masaya Otur", icon=":material/explore:", key=f"enter_{u_name}", type="primary", width="stretch"):
                        _enter_universe(u_name)

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        with st.expander("Yeni Bir Evren Kur", icon=":material/add:", expanded=(len(universes) == 0)):
            with st.form("form_create_universe"):
                new_u_name = st.text_input("Evren Adı", placeholder="Örn: Asterfall, Faerun, Eldoria...")
                submitted = st.form_submit_button("Dünyayı Kur ve Gir", type="primary", width="stretch")

                if submitted:
                    cleaned = new_u_name.strip()
                    if not cleaned:
                        st.error("Lütfen yeni evren için bir ad yazın.")
                    elif cleaned in universes:
                        st.error(f"'{cleaned}' adında bir evren zaten var.")
                    elif create_universe(cleaned):
                        _enter_universe(cleaned)
                    else:
                        st.error("Evren oluşturulamadı.")
