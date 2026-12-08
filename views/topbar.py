import base64
import json
import os
import time
from urllib.parse import quote
import streamlit as st
from database import get_active_universe
from worldManager import WorldManager
from utils.audio import find_sfx_file
from utils.constants import has_custom_dm_pin, is_dm_mode, update_dm_pin
from utils.dice import ALLOWED_DICE_SIDES, format_modifier, get_modifier, roll_dice_values
from utils.invite import build_invite_url, get_local_ips, get_tunnel_status, start_cloudflare_tunnel, stop_cloudflare_tunnel
from utils.theme import get_theme_mode, render_roll_toast, render_theme_toggle_button

_SFX_MIME_MAP = {
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".m4a": "audio/mp4",
}


def _record_roll(roller: str, res: dict):
    """Geçerli zar sonucunu RAM üzerindeki küresel kayda yazar ve sayfayı yeniler."""
    if res.get("valid"):
        WorldManager.set_last_global_roll(
            roller=roller,
            dice_expr=res["expr"],
            rolls=res["rolls"],
            total=res["total"],
            is_nat20=res["is_nat20"],
            is_nat1=res["is_nat1"],
        )
        st.session_state["last_local_roll"] = {**res, "roller": roller}
        st.rerun()


def _play_dice_sfx(roll: dict):
    """Nat 20 veya Nat 1 atıldığında ses dosyasını (yoksa Web Audio sentetik sesini) bir kez çalar."""
    sfx_kind = "nat20" if roll.get("is_nat20") else ("nat1" if roll.get("is_nat1") else "")
    if not sfx_kind or st.session_state.get("sfx_played_id") == roll.get("id"):
        return
    st.session_state["sfx_played_id"] = roll.get("id")

    audio_data_uri = ""
    sfx_path = find_sfx_file(sfx_kind)
    if sfx_path and os.path.getsize(sfx_path) <= 2_000_000:
        ext = os.path.splitext(sfx_path)[1].lower()
        mime = _SFX_MIME_MAP.get(ext, "audio/mpeg")
        with open(sfx_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        audio_data_uri = f"data:{mime};base64,{b64}"

    if audio_data_uri:
        script = (
            f'<script>'
            f'try {{ const a = new Audio("{audio_data_uri}"); a.volume = 0.55; a.play().catch(()=>{{}}); }} catch(e) {{}}'
            f'</script>'
        )
    else:
        notes_js = "[523.25, 659.25, 783.99, 1046.5]" if sfx_kind == "nat20" else "[293.66, 220.0]"
        wave = "triangle" if sfx_kind == "nat20" else "sawtooth"
        script = (
            f'<script>'
            f'try {{ const AC = window.AudioContext || window.webkitAudioContext; '
            f'if (AC) {{ const c = new AC(); {notes_js}.forEach((freq, i) => {{ '
            f'const o = c.createOscillator(), g = c.createGain(); '
            f'o.type = "{wave}"; o.frequency.value = freq; '
            f'g.gain.setValueAtTime(0.06, c.currentTime + i * 0.09); '
            f'g.gain.exponentialRampToValueAtTime(0.001, c.currentTime + i * 0.09 + 0.25); '
            f'o.connect(g); g.connect(c.destination); '
            f'o.start(c.currentTime + i * 0.09); o.stop(c.currentTime + i * 0.09 + 0.26); }}); }} }} catch(e) {{}}'
            f'</script>'
        )
    st.html(script, unsafe_allow_javascript=True)


@st.fragment(run_every=4)
def _render_roll_listener():
    """RAM'deki son zarı dinler; yeni zarda süreyi sıfırlayarak sağ alt bildirimi 3.4 sn gösterir."""
    roll = WorldManager.get_last_global_roll()
    if not roll:
        return
    now = time.time()
    try:
        age = now - float(roll["id"])
    except (ValueError, TypeError):
        age = 999

    is_new_roll = st.session_state.get("active_toast_id") != roll["id"]
    if is_new_roll:
        if age > 6.0:
            return
        st.session_state["active_toast_id"] = roll["id"]
        st.session_state["toast_started_at"] = now
        st.session_state["toast_anim_flip"] = not st.session_state.get("toast_anim_flip", False)
        _play_dice_sfx(roll)
    else:
        started_at = st.session_state.get("toast_started_at", 0.0)
        if (now - started_at) > 3.6:
            return

    anim_name = "rpgToastCycleB" if st.session_state.get("toast_anim_flip") else "rpgToastCycleA"
    render_roll_toast(roll, anim_name=anim_name)


def _build_soundboard_url() -> str:
    """Aktif evren ve temayı koruyan yeni sekme Ses Masası adresini üretir."""
    active_u = get_active_universe()
    url = "?page=__soundboard__"
    if active_u:
        url += f"&u={quote(active_u)}"
    if get_theme_mode() == "dark":
        url += "&theme=dark"
    return url


def _render_dm_settings_popover(active_u: str):
    """DM için tek açılır pencerede Oyuncu Davet Linkleri ve Şifre Değiştirme panelini çizer."""
    tab_inv, tab_pin = st.tabs(["Oyuncu Davet", "DM Şifresi"])

    with tab_inv:
        st.caption(":material/wifi: **Aynı Wi-Fi / VPN Linki**")
        ips = get_local_ips()
        st.code(build_invite_url(ips[0], universe_name=active_u), language=None)
        if len(ips) > 1:
            with st.expander(f"Diğer yerel IP'ler ({len(ips) - 1})"):
                for extra_ip in ips[1:]:
                    st.code(build_invite_url(extra_ip, universe_name=active_u), language=None)
        st.caption("Aynı ağdaki oyuncular bu linkten doğrudan Oyuncu Modu ile girer.")

        st.divider()
        st.caption(":material/public: **Geçici Online Link (Farklı Evler)**")
        t_state = get_tunnel_status()
        if t_state["running"] and t_state["url"]:
            tunnel_url = build_invite_url(t_state["url"], universe_name=active_u)
            st.success("Geçici tünel açık")
            st.code(tunnel_url, language=None)
            if st.button("Tüneli Kapat", icon=":material/stop:", key="top_stop_tunnel_btn", width="stretch"):
                stop_cloudflare_tunnel()
                st.rerun()
        elif t_state["available"]:
            if st.button("Geçici Online Link Oluştur", icon=":material/share:", key="top_start_tunnel_btn", type="primary", width="stretch"):
                with st.spinner("Cloudflare tüneli başlatılıyor..."):
                    ok, msg = start_cloudflare_tunnel()
                if ok:
                    st.rerun()
                st.error(msg)
        else:
            st.info("Farklı evlerden tek linkle giriş için bilgisayarda `cloudflared` kurulu olmalıdır:")
            st.code("winget install Cloudflare.cloudflared", language="powershell")

    with tab_pin:
        if has_custom_dm_pin():
            st.caption("Özel DM şifresi aktif; tüm evrenlerde geçerlidir.")
        else:
            st.caption("Varsayılan şifre (`1234`) kullanılıyor. Online oyun öncesi değiştirmeniz önerilir.")

        with st.form("form_change_dm_pin", clear_on_submit=True):
            cur_pin = st.text_input("Mevcut Şifre", type="password", key="cfg_cur_pin")
            new_pin = st.text_input("Yeni Şifre", type="password", key="cfg_new_pin")
            new_pin2 = st.text_input("Yeni Şifre (Tekrar)", type="password", key="cfg_new_pin2")
            if st.form_submit_button("Şifreyi Güncelle", type="primary", width="stretch"):
                if new_pin != new_pin2:
                    st.error("Yeni şifreler birbiriyle eşleşmiyor.")
                else:
                    ok, msg = update_dm_pin(cur_pin, new_pin)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)


def render_topbar():
    """Sayfanın en üstünde Günlük, Harita, DM/Savaş, Ses Masası, Zar At, Davet/Ayar ve Tema çubuğunu çizer."""
    dm_mode = is_dm_mode()
    active_u = get_active_universe()
    current_page = st.query_params.get("page", "")
    combat_active = (not dm_mode) and bool(WorldManager.get_encounter().get("is_active"))

    with st.container(border=True, key="rpg_topbar"):
        if dm_mode:
            c_sess, c_home, c_combat, c_sound, c_dice, c_cfg, c_theme = st.columns(
                [1.0, 0.95, 1.15, 1.1, 1.0, 1.25, 1.05],
                vertical_alignment="center",
            )
        elif combat_active:
            c_sess, c_home, c_combat, c_sound, c_dice, c_theme = st.columns(
                [1.05, 1.0, 1.25, 1.15, 1.05, 1.15],
                vertical_alignment="center",
            )
            c_cfg = None
        else:
            c_sess, c_home, c_sound, c_dice, c_theme = st.columns(
                [1.1, 1.1, 1.2, 1.15, 1.2],
                vertical_alignment="center",
            )
            c_combat = None
            c_cfg = None

        # Gezinme butonları
        if c_sess.button(
            "Günlük",
            icon=":material/history_edu:",
            key="top_sessions_btn",
            type="primary" if current_page == "__sessions__" else "secondary",
            width="stretch",
        ):
            st.query_params["page"] = "__sessions__"
            st.rerun()

        if c_home.button(
            "Harita",
            icon=":material/map:",
            key="top_home_btn",
            type="primary" if current_page == "__world_map__" else "secondary",
            width="stretch",
        ):
            st.query_params.pop("focus", None)
            st.query_params.pop("sid", None)
            st.query_params["page"] = "__world_map__"
            st.rerun()

        if c_combat is not None:
            if dm_mode:
                if c_combat.button(
                    "DM Masası",
                    icon=":material/swords:",
                    key="top_dm_screen_btn",
                    type="primary" if current_page == "__dm_screen__" else "secondary",
                    width="stretch",
                ):
                    st.query_params["page"] = "__dm_screen__"
                    st.rerun()
            elif combat_active:
                if c_combat.button(
                    "Savaş Sırası",
                    icon=":material/swords:",
                    key="top_player_combat_btn",
                    type="primary" if current_page == "__player_combat__" else "secondary",
                    width="stretch",
                ):
                    st.query_params["page"] = "__player_combat__"
                    st.rerun()

        c_sound.link_button(
            "Ses Masası",
            url=_build_soundboard_url(),
            icon=":material/music_note:",
            width="stretch",
        )

        with c_dice.popover("Zar At", icon=":material/casino:", width="stretch"):
            roller_name = "DM" if dm_mode else "Oyuncu"
            stats = {}
            if not dm_mode:
                players_names = sorted(
                    e.name for e in WorldManager.get_entity_summaries(include_secret=False) if e.is_player
                )
                chosen = st.selectbox("Karakter", options=["Serbest"] + players_names, key="top_dice_char")
                if chosen != "Serbest":
                    ent = WorldManager.getEntityByName(chosen)
                    if ent and ent.character:
                        try:
                            stats = json.loads(ent.character.stats_json or "{}")
                        except (json.JSONDecodeError, TypeError):
                            stats = {}
                    roller_name = chosen

            d1, d2 = st.columns([1, 2])
            count = d1.number_input("Adet", 1, 10, 1, 1, key="top_dice_count")
            mode = d2.radio(
                "Atış Modu",
                options=["normal", "adv", "dis"],
                key="top_dice_mode",
                horizontal=True,
                format_func=lambda m: {"normal": "Normal", "adv": "Avantaj", "dis": "Dezavantaj"}[m],
            )
            for row_dice in (ALLOWED_DICE_SIDES[:3], ALLOWED_DICE_SIDES[3:6]):
                cols = st.columns(3)
                for col, sides in zip(cols, row_dice):
                    if col.button(f"d{sides}", key=f"top_die_{sides}", width="stretch"):
                        res = roll_dice_values(int(count), sides, mode=mode)
                        _record_roll(roller_name, res)
            if st.button("d20", key="top_die_20", width="stretch"):
                res = roll_dice_values(int(count), 20, mode=mode)
                _record_roll(roller_name, res)

            if (not dm_mode) and stats:
                st.divider()
                st.caption("Save Throw")
                for stat_row in (("STR", "DEX", "CON"), ("INT", "WIS", "CHA")):
                    scols = st.columns(3)
                    for scol, stat_key in zip(scols, stat_row):
                        mod = get_modifier(stats.get(stat_key, 10))
                        mod_str = format_modifier(stats.get(stat_key, 10))
                        if scol.button(stat_key, key=f"top_stat_{stat_key}", help=f"{stat_key} {mod_str}", width="stretch"):
                            res = roll_dice_values(1, 20, mod, mode)
                            _record_roll(f"{roller_name} - {stat_key}", res)

        if c_cfg is not None:
            with c_cfg.popover("Davet & Ayar", icon=":material/settings:", width="stretch"):
                _render_dm_settings_popover(active_u)

        # En sağda: Gece Modu / Parşömen
        with c_theme:
            render_theme_toggle_button("top_theme_toggle")
    _render_roll_listener()
