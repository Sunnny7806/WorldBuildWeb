import os
import streamlit as st
from worldManager import WorldManager
from utils.audio import AUDIO_DIR, SFX_DIR, find_sfx_file, list_audio_tracks, resolve_track_path
from utils.constants import is_dm_mode
from utils.theme import render_page_header


@st.fragment(run_every=5)
def _player_audio_sync(current_sig: tuple):
    """Oyuncu sekmesinde DM şarkıyı değiştirdiğinde yalnızca o anda yeniler."""
    latest = WorldManager.get_audio_state()
    latest_sig = (latest.is_playing, latest.track_path, latest.updated_at)
    if latest_sig != current_sig:
        st.rerun()


def render_soundboard_view():
    """Ayrı sekmede kesintisiz çalışan klasör tabanlı ses ve ambiyans masasını çizer."""
    dm_mode = is_dm_mode()
    render_page_header(
        "Ses & Ambiyans Masası",
        subtitle="Bu sekmeyi açık tutun; wiki sayfaları arasında gezerken müzik kesilmez.",
        page_key="soundboard",
    )

    state = WorldManager.get_audio_state()
    active_path = resolve_track_path(state.track_path)
    is_active = bool(state.is_playing and active_path)

    with st.container(border=True):
        c_info, c_ctrl = st.columns([3.5, 1], vertical_alignment="center")
        if is_active:
            track_title = os.path.splitext(os.path.basename(state.track_path))[0]
            cat_name = state.track_path.split("/")[0] if "/" in state.track_path else "Müzik"
            c_info.markdown(f":material/graphic_eq: **Şu An Çalıyor:** {track_title} · *{cat_name}*")
            if dm_mode and c_ctrl.button("Durdur", icon=":material/stop:", key="sb_stop_audio", width="stretch"):
                WorldManager.save_audio_state(False, state.track_path)
                st.rerun()
            st.audio(active_path, loop=True, autoplay=True, width="stretch")
        else:
            c_info.info("Şu an aktif çalan bir parça yok.")
            if not dm_mode and c_ctrl.button("Yenile", icon=":material/refresh:", key="sb_sync_refresh", width="stretch"):
                st.rerun()

    if not dm_mode:
        st.caption("Oyuncu modundasınız: DM parça değiştirdiğinde bu sekme otomatik güncellenir (tarayıcı engellerse bir kez oynata basın).")
        _player_audio_sync((state.is_playing, state.track_path, state.updated_at))
        return

    st.divider()
    catalog = list_audio_tracks()
    categories = list(catalog.keys())

    if not categories:
        st.info(f"Henüz kategori klasörü yok. `{AUDIO_DIR}` içine klasörler oluşturup ses dosyaları ekleyebilirsiniz.")
    else:
        tabs = st.tabs(categories)
        for tab, cat in zip(tabs, categories):
            with tab:
                tracks = catalog[cat]
                if not tracks:
                    st.caption(f"Bu kategori boş. Doğrudan `audio/{cat}/` klasörüne `.mp3`, `.wav`, `.ogg` veya `.m4a` dosyaları atabilirsiniz.")
                    continue
                for tr in tracks:
                    playing_this = is_active and (tr["rel_path"] == state.track_path)
                    with st.container(border=True):
                        c_name, c_btn = st.columns([4, 1], vertical_alignment="center")
                        label = f":material/volume_up: **{tr['name']}**" if playing_this else tr["name"]
                        c_name.markdown(label)
                        if c_btn.button(
                            "Çalıyor" if playing_this else "Çal",
                            icon=":material/play_arrow:",
                            key=f"sb_play_{tr['rel_path']}",
                            type="primary" if playing_this else "secondary",
                            width="stretch",
                        ):
                            WorldManager.save_audio_state(True, tr["rel_path"])
                            st.rerun()

    st.divider()
    with st.expander(":material/bolt: Zar Efekt Klasörü (Nat 20 / Nat 1)", expanded=False):
        n20 = find_sfx_file("nat20")
        n1 = find_sfx_file("nat1")
        st.caption(f"Özel kritik sesleri için `{SFX_DIR}` içine `nat20.*` veya `nat1.*` dosyası koyabilirsiniz.")
        st.write(f"- **Nat 20 Sesi:** `{os.path.basename(n20)}`" if n20 else "- **Nat 20 Sesi:** Yerleşik sentetik fanfar (özel dosya yok)")
        st.write(f"- **Nat 1 Sesi:** `{os.path.basename(n1)}`" if n1 else "- **Nat 1 Sesi:** Yerleşik düşüş tonu (özel dosya yok)")
