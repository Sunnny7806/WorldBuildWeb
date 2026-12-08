import streamlit as st
from database import set_active_universe
from utils.universe import list_universes
from views.universe_selector import render_universe_selector
from views.sidebar import render_sidebar
from views.topbar import render_topbar
from views.home import render_home_view, render_world_map_view
from views.entity_detail import render_entity_detail_view
from views.create import render_create_view
from views.dm_screen import render_dm_screen
from views.player_combat_view import render_player_combat_view
from views.session import render_session_view
from views.soundboard import render_soundboard_view
from utils.theme import apply_parchment_theme, get_theme_mode

#TÜM FRONTEND KODLARININ UYGULAMADA GÖRÜNMESİNİ SAĞLAYAN THE KOD.

# Streamlit sayfa yapılandırması
st.set_page_config(
    page_title="RPG Wiki",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "theme_mode" not in st.session_state:
    url_theme = st.query_params.get("theme")
    st.session_state["theme_mode"] = url_theme if url_theme in ("parchment", "dark") else "parchment"
apply_parchment_theme(get_theme_mode())

active_universe = st.session_state.get("active_universe")
if not active_universe:
    url_universe = st.query_params.get("u")
    if url_universe and url_universe in list_universes():
        active_universe = url_universe
        st.session_state["active_universe"] = active_universe

if not active_universe:
    render_universe_selector()
else:
    set_active_universe(active_universe)
    if st.query_params.get("u") != active_universe:
        st.query_params["u"] = active_universe

    # 1. Üst araç çubuğu & Sol kart menüsü
    render_topbar()
    render_sidebar()

    # 2. Sayfa yönlendirmesi (Routing)
    page = st.query_params.get("page")

    if page == "__new__":
        render_create_view()
    elif page == "__dm_screen__":
        render_dm_screen()
    elif page == "__sessions__":
        render_session_view()
    elif page == "__player_combat__":
        render_player_combat_view()
    elif page == "__soundboard__":
        render_soundboard_view()
    elif page == "__world_map__":
        render_world_map_view()
    elif page:
        render_entity_detail_view(page)
    else:
        render_home_view()
