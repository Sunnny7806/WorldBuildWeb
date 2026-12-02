import os
import streamlit as st
from linker import WikiLinker
from worldManager import WorldManager
from utils.media import saveUploadedImage
from utils.constants import TYPE_ICONS, goTo, is_dm_mode, is_visible, renderLinks
from components.map import PIN_KIND_META, get_pin_display, interactiveMap

_NOTE_PIN_KINDS = ("room", "trap", "puzzle", "loot")


def _get_visible_aliases() -> dict:
    """Aktif moda göre görünür varlıkların alias haritasını döner."""
    raw = WikiLinker.buildAliasMap()
    return {k: v for k, v in raw.items() if is_visible(v)}


def _render_selected_note_pin(pin, entity_id: str, selected_key: str, dm_mode: bool):
    """Haritada tıklanan serbest oda/tuzak/bulmaca notunun detay ve DM düzenleme kartını çizer."""
    icon, title, kind_label = get_pin_display(pin, None)
    badge = " · 🔒 Oyuncuya Gizli" if (dm_mode and pin.is_secret) else ""

    with st.container(border=True):
        h_col, close_col = st.columns([5, 1])
        h_col.markdown(f"### {icon} {title}")
        h_col.caption(f"{kind_label}{badge} · Konum (X: %{pin.x}, Y: %{pin.y})")
        if close_col.button("✕ Kapat", key=f"close_dpin_{pin.id}", width="stretch"):
            st.session_state.pop(selected_key, None)
            st.rerun()

        aliases = _get_visible_aliases()
        has_img = bool(pin.image_path and os.path.exists(pin.image_path))
        if has_img:
            txt_col, img_col = st.columns([1.8, 1])
            with txt_col:
                if pin.note_text:
                    st.markdown(renderLinks(pin.note_text, aliases), unsafe_allow_html=True)
                else:
                    st.caption("Bu nokta için yazılı not eklenmemiş.")
            with img_col:
                st.image(pin.image_path, width="stretch")
        else:
            if pin.note_text:
                st.markdown(renderLinks(pin.note_text, aliases), unsafe_allow_html=True)
            else:
                st.caption("Bu nokta için yazılı not eklenmemiş.")

        if dm_mode:
            act1, act2 = st.columns(2)
            vis_label = "👁️ Oyunculara Aç" if pin.is_secret else "🔒 Oyunculara Gizle"
            if act1.button(vis_label, key=f"tog_sec_pin_{pin.id}", width="stretch"):
                WorldManager.update_map_pin(pin.id, is_secret=not pin.is_secret)
                st.rerun()
            if act2.button("🗑️ Pini Sil", key=f"del_sel_pin_{pin.id}", width="stretch"):
                WorldManager.delete_map_pin(pin.id)
                st.session_state.pop(selected_key, None)
                st.rerun()

            with st.expander("✏️ Pin Notunu / Görselini Düzenle"):
                with st.form(f"form_edit_dpin_{pin.id}"):
                    c_k, c_l = st.columns([1, 2])
                    cur_kind = pin.pin_kind if pin.pin_kind in _NOTE_PIN_KINDS else "room"
                    ed_kind = c_k.selectbox(
                        "Pin Türü",
                        options=list(_NOTE_PIN_KINDS),
                        index=_NOTE_PIN_KINDS.index(cur_kind),
                        format_func=lambda k: f"{PIN_KIND_META[k]['icon']} {PIN_KIND_META[k]['label']}",
                        key=f"ed_pk_{pin.id}",
                    )
                    ed_label = c_l.text_input("Başlık *", value=pin.label or "", key=f"ed_pl_{pin.id}")
                    ed_note = st.text_area("Oda / Bulmaca / Tuzak Notu", value=pin.note_text or "", key=f"ed_pn_{pin.id}")
                    ed_img = st.file_uploader(
                        "Yeni Oda / Bulmaca Görseli Yükle (İsteğe Bağlı)",
                        type=["png", "jpg", "jpeg", "webp"],
                        key=f"ed_pi_{pin.id}",
                    )
                    ed_rm_img = st.checkbox("Mevcut görseli kaldır", value=False, key=f"ed_prm_{pin.id}") if has_img else False
                    ed_sec = st.checkbox("Oyunculara gizle (Fog-of-War)", value=bool(pin.is_secret), key=f"ed_ps_{pin.id}")
                    if st.form_submit_button("💾 Değişiklikleri Kaydet", type="primary", width="stretch"):
                        updates = {
                            "pin_kind": ed_kind,
                            "label": ed_label.strip(),
                            "note_text": ed_note,
                            "is_secret": ed_sec,
                        }
                        if ed_img:
                            updates["image_path"] = saveUploadedImage(ed_img, max_dim=1600)
                        elif ed_rm_img:
                            updates["image_path"] = ""
                        WorldManager.update_map_pin(pin.id, **updates)
                        st.rerun()


def _render_district_pin_creator(entity_id: str, pending_key: str):
    """DM haritada bir noktaya tıkladığında oda notu veya mevcut kart pini ekleme formunu çizer."""
    clicked_x, clicked_y = st.session_state[pending_key]
    with st.container(border=True):
        st.success(f"🎯 Kat planında nokta seçildi (X: %{clicked_x}, Y: %{clicked_y})")
        tab_note, tab_card = st.tabs(["🚪 Oda / Tuzak / Bulmaca Notu", "🔗 Var Olan Kartı Bağla"])

        with tab_note:
            with st.form(f"form_new_dnote_{entity_id}"):
                c_k, c_l = st.columns([1, 2])
                kind = c_k.selectbox(
                    "Pin Türü",
                    options=list(_NOTE_PIN_KINDS),
                    format_func=lambda k: f"{PIN_KIND_META[k]['icon']} {PIN_KIND_META[k]['label']}",
                )
                label = c_l.text_input("Pin Başlığı *", placeholder="Örn: Oda 2 — Mühürlü Sunak")
                note_text = st.text_area(
                    "Açıklama / Oda Notu ([Kart Adı] linkleri çalışır)",
                    placeholder="Örn: Duvardaki rünler çözüldüğünde gizli geçit açılır.",
                )
                note_img = st.file_uploader(
                    "Oda / Bulmaca Görseli (İsteğe Bağlı)",
                    type=["png", "jpg", "jpeg", "webp"],
                    key=f"new_dpin_img_{entity_id}",
                )
                is_sec = st.checkbox("Oyunculara gizle (DM sırrı / tuzak)", value=False)
                b_save, b_cancel = st.columns([2, 1])
                submitted = b_save.form_submit_button("📌 Not Pinini Kaydet", type="primary", width="stretch")
                cancelled = b_cancel.form_submit_button("❌ İptal", width="stretch")
                if cancelled:
                    st.session_state.pop(pending_key, None)
                    st.rerun()
                if submitted:
                    clean_label = label.strip()
                    if not clean_label:
                        st.error("Lütfen pin için bir başlık girin.")
                    else:
                        img_path = saveUploadedImage(note_img, max_dim=1600) if note_img else ""
                        WorldManager.add_map_pin(
                            map_type="district",
                            location_id=entity_id,
                            target_entity_id=None,
                            x=float(clicked_x),
                            y=float(clicked_y),
                            label=clean_label,
                            pin_kind=kind,
                            note_text=note_text,
                            image_path=img_path,
                            is_secret=is_sec,
                        )
                        st.session_state.pop(pending_key, None)
                        st.rerun()

        with tab_card:
            candidates = sorted(
                (e for e in WorldManager.get_entity_summaries(include_secret=True) if e.id != entity_id),
                key=lambda e: (e.entity_type, e.name.lower()),
            )
            if not candidates:
                st.info("Bağlanabilecek başka bir kart henüz yok.")
            else:
                sel_ent = st.selectbox(
                    "Haritaya Yerleştirilecek Kart",
                    options=candidates,
                    format_func=lambda x: f"{TYPE_ICONS.get(x.entity_type, '📍')} {x.name}",
                    key=f"sel_dcard_{entity_id}",
                )
                c_lbl, c_sec = st.columns([2, 1])
                custom_lbl = c_lbl.text_input("Özel Etiket (İsteğe Bağlı)", key=f"lbl_dcard_{entity_id}")
                card_sec = c_sec.checkbox("Pini gizle (Fog-of-War)", value=False, key=f"sec_dcard_{entity_id}")
                bc1, bc2 = st.columns([2, 1])
                if bc1.button("📌 Kart Pinini Kaydet", key=f"save_dcard_{entity_id}", type="primary", width="stretch"):
                    WorldManager.add_map_pin(
                        map_type="district",
                        location_id=entity_id,
                        target_entity_id=sel_ent.id,
                        x=float(clicked_x),
                        y=float(clicked_y),
                        label=custom_lbl.strip(),
                        pin_kind="entity",
                        is_secret=card_sec,
                    )
                    st.session_state.pop(pending_key, None)
                    st.rerun()
                if bc2.button("❌ İptal", key=f"cancel_dcard_{entity_id}", width="stretch"):
                    st.session_state.pop(pending_key, None)
                    st.rerun()


def _render_district_map_settings(entity, pins: list, map_path: str, selected_key: str):
    """DM için kat planı yükleme ve tüm pinlerin Fog-of-War / silme yönetim panelini çizer."""
    with st.expander("⚙️ Zindan / Mekan Haritası & Pin Yönetimi"):
        t_img, t_pins = st.tabs(["🖼️ Kat Planı Görseli", "📌 Pinleri Yönet"])

        with t_img:
            upload = st.file_uploader(
                "Tek Katlı Kat Planı / Harita Yükle",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"up_dist_map_{entity.id}",
            )
            c_up, c_rm = st.columns(2)
            if c_up.button("💾 Kat Planını Kaydet", key=f"save_dmap_{entity.id}", width="stretch", disabled=not upload):
                saved = saveUploadedImage(upload, max_dim=2400)
                WorldManager.updateEntity(entity.id, map_image_path=saved)
                st.rerun()
            if map_path and c_rm.button("🗑️ Haritayı Kaldır", key=f"rm_dmap_{entity.id}", width="stretch"):
                WorldManager.updateEntity(entity.id, map_image_path="")
                st.rerun()

        with t_pins:
            if not pins:
                st.caption("Bu haritada henüz kayıtlı pin yok.")
                return
            for p, ent in pins:
                icon, title, _ = get_pin_display(p, ent)
                sec_flag = bool(p.is_secret or (ent.is_secret if ent else False))
                status_text = "🔒 Gizli" if sec_flag else "👁️ Açık"
                c_info, c_act, c_vis, c_del = st.columns([3, 1, 1.2, 0.8])
                c_info.write(f"{icon} **{title}** — (X: %{p.x}, Y: %{p.y}) · {status_text}")
                if ent:
                    if c_act.button("Git", key=f"go_dpin_{p.id}", width="stretch"):
                        goTo(ent.name)
                        st.rerun()
                else:
                    if c_act.button("Not", key=f"open_dpin_{p.id}", width="stretch"):
                        st.session_state[selected_key] = p.id
                        st.rerun()
                tog_lbl = "Aç" if p.is_secret else "Gizle"
                if c_vis.button(tog_lbl, key=f"mgr_vis_dpin_{p.id}", width="stretch"):
                    WorldManager.update_map_pin(p.id, is_secret=not p.is_secret)
                    st.rerun()
                if c_del.button("Sil", key=f"mgr_del_dpin_{p.id}", width="stretch"):
                    WorldManager.delete_map_pin(p.id)
                    if st.session_state.get(selected_key) == p.id:
                        st.session_state.pop(selected_key, None)
                    st.rerun()


def render_district_map(entity):
    """Mekan/Zindan (District) kartı için tek katlı harita ve pin sistemini çizer."""
    if not entity.district:
        return

    dm_mode = is_dm_mode()
    map_path = getattr(entity.district, "map_image_path", "") or ""
    has_map = bool(map_path and os.path.exists(map_path))
    pins = WorldManager.get_map_pins(map_type="district", location_id=entity.id, include_secret=dm_mode)

    if not dm_mode and not has_map and not pins:
        return

    st.divider()
    st.subheader(f"🗺️ {entity.name} — Kat Planı / Harita")

    map_key = f"district_map_{entity.id}"
    pending_key = f"{map_key}_pending"
    selected_key = f"{map_key}_selected_pin"
    selected_pin_id = st.session_state.get(selected_key)

    if has_map:
        interactiveMap(map_path, pins, key=map_key, selected_pin_id=selected_pin_id)
        if dm_mode:
            st.caption("💡 İpucu: Kat planına tıklayarak mevcut kart (NPC/Eşya/Canavar) veya oda/tuzak/bulmaca notu pini bırakabilirsiniz.")
    elif dm_mode:
        st.caption("Bu mekan için henüz tek katlı kat planı yüklenmemiş. Aşağıdan yükleyebilirsiniz.")

    if selected_pin_id:
        selected_pair = next(((p, e) for p, e in pins if p.id == selected_pin_id), None)
        if selected_pair and selected_pair[1] is None:
            _render_selected_note_pin(selected_pair[0], entity.id, selected_key, dm_mode)
        elif not selected_pair:
            st.session_state.pop(selected_key, None)

    if dm_mode and st.session_state.get(pending_key):
        _render_district_pin_creator(entity.id, pending_key)

    if dm_mode:
        _render_district_map_settings(entity, pins, map_path, selected_key)
