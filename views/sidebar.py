import streamlit as st
from database import get_active_universe
from worldManager import WorldManager
from utils.constants import MATERIAL_ICONS, goTo, is_dm_mode, verify_dm_pin

# SOLDAKİ KARTLARIN VE ARAMA ÇUBUĞUNUN OLDUĞU KISMIN KODLARI.

SIDEBAR_FILTERS = (
    ("all", "Tümü", lambda e: True),
    ("player", ":material/star: Oyuncu", lambda e: e.is_player),
    ("npc", ":material/person: NPC", lambda e: e.entity_type == "character" and not e.is_player),
    ("monster", ":material/skull: Canavar", lambda e: e.entity_type == "monster"),
    ("location", ":material/castle: Şehir", lambda e: e.entity_type == "location"),
    ("district", ":material/storefront: Mekan", lambda e: e.entity_type == "district"),
    ("faction", ":material/shield: Lonca", lambda e: e.entity_type == "faction"),
    ("item", ":material/diamond: Eşya", lambda e: e.entity_type == "item"),
    ("god", ":material/bolt: Tanrı", lambda e: e.entity_type == "god"),
    ("lore", ":material/menu_book: Lore", lambda e: e.entity_type == "lore"),
)


def render_sidebar():
    """Sol kenar çubuğunu aktif evren seçimi, kart arama, filtreleme ve renkli kart listesi olarak çizer."""
    dm_mode = is_dm_mode()
    active_u = get_active_universe()
    with st.sidebar:
        c_u1, c_u2 = st.columns([1.7, 1], vertical_alignment="center")
        c_u1.caption(f":material/public: Evren: **{active_u}**")
        if c_u2.button("Değiştir", icon=":material/swap_horiz:", key="sb_swap_universe_btn", width="stretch"):
            st.session_state.pop("active_universe", None)
            st.session_state["is_dm"] = False
            st.query_params.pop("u", None)
            st.query_params.pop("page", None)
            st.query_params.pop("focus", None)
            st.query_params.pop("sid", None)
            st.rerun()

        current_page = st.query_params.get("page", "")
        if st.button(
            "Evren Atlası",
            icon=":material/hub:",
            key="sb_atlas_btn",
            type="primary" if not current_page else "secondary",
            help="İnteraktif ilişki ağı (Evren Atlası) ana sayfasına dön",
            width="stretch",
        ):
            st.query_params.pop("page", None)
            st.query_params.pop("focus", None)
            st.query_params.pop("sid", None)
            st.rerun()

        c_m1, c_m2 = st.columns([1.7, 1], vertical_alignment="center")
        if dm_mode:
            c_m1.caption(":material/crown: Mod: **DM Aktif**")
            if c_m2.button("Oyuncu", icon=":material/lock:", key="sb_dm_logout_btn", help="Oyuncu moduna geç", width="stretch"):
                st.session_state["is_dm"] = False
                st.rerun()
        else:
            c_m1.caption(":material/shield: Mod: **Oyuncu**")
            with c_m2.popover("DM", icon=":material/key:", help="DM Girişi", width="stretch"):
                password = st.text_input("DM Şifresi", type="password", key="sb_dm_pass")
                if st.button("Giriş Yap", key="sb_dm_login_btn", type="primary", width="stretch"):
                    if verify_dm_pin(password):
                        st.session_state["is_dm"] = True
                        st.rerun()
                    st.error("DM notlarına bakamazsın dostum...")

        st.divider()
        st.subheader(":material/auto_stories: Kartlar")
        keyword = st.text_input("Ara", label_visibility="collapsed", placeholder="Kart içinde ara...")
        entities = (
            WorldManager.search_summaries(keyword, include_secret=dm_mode)
            if keyword
            else WorldManager.get_entity_summaries(include_secret=dm_mode)
        )

        visible_filters = [
            f for f in SIDEBAR_FILTERS if dm_mode or f[0] != "monster"
        ]
        if not dm_mode:
            entities = [e for e in entities if e.entity_type != "monster"]

        filter_labels = {key: label for key, label, _ in visible_filters}
        filter_preds = {key: pred for key, _, pred in visible_filters}

        selected_filter = st.pills(
            "Filtre",
            options=[key for key, _, _ in visible_filters],
            default="all",
            format_func=lambda k: filter_labels[k],
            label_visibility="collapsed",
            key="sb_entity_pills",
        )
        if selected_filter in filter_preds:
            entities = [e for e in entities if filter_preds[selected_filter](e)]

        st.caption(f"Toplam: **{len(entities)}** kart")

        for e in sorted(entities, key=lambda x: x.name):
            type_key = "player" if e.is_player else e.entity_type
            icon = MATERIAL_ICONS.get(type_key, ":material/description:")
            st.button(
                e.name,
                icon=icon,
                key=f"sb_card_{type_key}_{e.id}",
                on_click=goTo,
                args=(e.name,),
                width="stretch",
            )

        if dm_mode:
            st.divider()
            st.button("Yeni Kart Oluştur", icon=":material/add:", on_click=goTo, args=("__new__",), width="stretch")
