import streamlit as st
from worldManager import WorldManager
from linker import WikiLinker
from utils.constants import TYPE_ICONS, goTo, is_dm_mode, is_visible, renderLinks
from utils.theme import render_page_header, render_timeline_card_header
from components.timeline import build_short_teaser, interactiveTimeline


def _render_sessions_tab(sessions: list, aliases: dict, dm_mode: bool):
    """Oturum Günlüğü (Sessions) ekleme, düzenleme ve Fog-of-War panelini çizer."""
    if dm_mode:
        with st.expander("➕ Yeni Session Ekle"):
            with st.form("form_create_session", clear_on_submit=True):
                c1, c2 = st.columns([1, 3])
                ses_num = c1.number_input("Session No", min_value=1, value=WorldManager.get_next_session_number(), step=1)
                ses_title = c2.text_input("Başlık *")
                date = st.text_input("Session'ın Oynandığı Tarih (İsteğe Bağlı)")
                session_notes = st.text_area("Session Kaydı")
                dm_notes = st.text_area("Session Hakkında DM Notları")
                published = st.checkbox("Oyunculara Yayınla", value=False)
                if st.form_submit_button("💾 Oturumu Kaydet", type="primary"):
                    ses_title = ses_title.strip()
                    if not ses_title:
                        st.error("Başlık boş olamaz")
                    else:
                        WorldManager.create_session(ses_num, ses_title, date, session_notes, dm_notes, published)
                        st.rerun()

        with st.expander("Toplu Bilgi Gizleme Ayarı"):
            fc1, fc2 = st.columns(2)
            if fc1.button("PC dışındaki tüm kartları kilitle", key="btn_bulk_lock"):
                WorldManager.bulk_set_visibility(only_non_pc=True, visible=False)
                st.rerun()
            if fc2.button("Tüm kartların kilidini aç", key="btn_bulk_rev"):
                WorldManager.bulk_set_visibility(only_non_pc=False, visible=True)
                st.rerun()

    if not sessions:
        st.info("Henüz kaydedilmiş bir session notu bulunmamaktadır.")
        return

    selected_sid = st.query_params.get("sid", "")
    for idx, s in enumerate(reversed(sessions)):
        icon = ("🟢 " if s.is_published else "📝 ") if dm_mode else ""
        date_suffix = f" — 📅 {s.session_date}" if s.session_date else ""
        is_expanded = (s.id == selected_sid) if selected_sid else (idx == 0)
        with st.expander(f"{icon}Session {s.session_number}: {s.title}{date_suffix}", expanded=is_expanded):
            st.markdown(renderLinks(s.summary_player, aliases) if s.summary_player else "Özet henüz eklenmemiş", unsafe_allow_html=True)
            if dm_mode and s.dm_notes:
                st.warning("DM Session Notları")
                st.markdown(renderLinks(s.dm_notes, aliases), unsafe_allow_html=True)
            if dm_mode:
                combined_text = (s.summary_player or "") + "\n" + (s.dm_notes or "")
                mentions = WorldManager.analyze_session_mention(combined_text)
                secret_cards = mentions["secret"]
                locked_cards = mentions["locked_details"]
                if secret_cards or locked_cards:
                    with st.expander(f"Oturumda geçen kartlar ({len(secret_cards)} Gizli, {len(locked_cards)} Kilitli)"):
                        if secret_cards:
                            st.caption("Gizli Kartlar")
                            for ent in secret_cards:
                                c1, c2, c3, c4 = st.columns([3, 2, 2, 1.5])
                                c1.write(f"**{ent.name}**")
                                if c2.button("Kartı Göster(Kısmen)", key=f"rev_base_{s.id}_{ent.id}"):
                                    WorldManager.reveal_entity_to_players(ent.id, full=False)
                                    st.rerun()
                                if c3.button("Kartı göster(Tamamen)", key=f"rev_full_{s.id}_{ent.id}"):
                                    WorldManager.reveal_entity_to_players(ent.id, full=True)
                                    st.rerun()
                                c4.button("Git", key=f"go_sec_{s.id}_{ent.id}", on_click=goTo, args=(ent.name,))
                        if locked_cards:
                            st.caption("Detayları Gizlenmiş Kartlar")
                            for ent in locked_cards:
                                lc1, lc2 = st.columns([4, 1.5])
                                lc1.write(f"**{ent.name}**")
                                lc2.button("Ayarla ➔", key=f"go_lock_{s.id}_{ent.id}", on_click=goTo, args=(ent.name,))
                with st.expander("✏️ Düzenle/Sil"):
                    with st.form(f"form_edit_session_{s.id}"):
                        c1, c2 = st.columns([1, 3])
                        ses_num = c1.number_input("Session No", min_value=1, value=s.session_number, step=1, key=f"ed_nums_{s.id}")
                        ses_title = c2.text_input("Başlık *", value=s.title, key=f"ed_title_{s.id}")
                        date = st.text_input("Session'ın Oynandığı Tarih (İsteğe Bağlı)", s.session_date, key=f"ed_date_{s.id}")
                        session_notes = st.text_area("Session Kaydı", value=s.summary_player, key=f"ed_note_{s.id}")
                        dm_notes = st.text_area("Session Hakkında DM Notları", s.dm_notes, key=f"ed_dm_note_{s.id}")
                        published = st.checkbox("Oyunculara Yayınla", value=s.is_published, key=f"ed_pub_{s.id}")
                        if st.form_submit_button("💾 Oturumu Kaydet", type="primary"):
                            ses_title = ses_title.strip()
                            if not ses_title:
                                st.error("Başlık boş olamaz")
                            else:
                                WorldManager.update_session(
                                    s.id, session_number=ses_num, title=ses_title, session_date=date,
                                    summary_player=session_notes, dm_notes=dm_notes, is_published=published,
                                )
                                st.rerun()
                    if st.button("🗑️ Session ı sil.", key=f"del_ses_{s.id}"):
                        WorldManager.delete_session(s.id)
                        st.rerun()


def _get_entity_picker_options() -> list:
    """Olaylara bağlanabilecek tüm varlık özetlerini sıralı döner."""
    return [None] + sorted(
        WorldManager.get_entity_summaries(include_secret=True),
        key=lambda e: (e.entity_type, e.name.lower()),
    )


def _format_entity_opt(ent) -> str:
    if ent is None:
        return "— Bağlı Wiki Kartı Yok —"
    return f"{TYPE_ICONS.get(ent.entity_type, '📍')} {ent.name}"


def _render_timeline_detail(selected: dict, events: list, sessions: list, aliases: dict, dm_mode: bool) -> bool:
    """Seçilen olayın veya oturumun tam detay sayfasını çizer. Bulunamazsa False döner."""
    kind = selected.get("kind")
    item_id = selected.get("id")

    if kind == "event":
        ev = next((e for e in events if e.id == item_id), None)
        if not ev:
            return False

        linked_ent = WorldManager.get_summary_by_id(ev.linked_entity_id) if ev.linked_entity_id else None
        visible_linked = linked_ent if (linked_ent and is_visible(linked_ent)) else None

        nav_left, nav_right = st.columns([1.2, 2])
        if nav_left.button("← Zaman Çizelgesine Dön", key="btn_tl_back", width="stretch"):
            st.session_state.pop("tl_selected", None)
            st.rerun()
        if visible_linked:
            nav_right.button(
                f"🔗 Bağlı Sayfa: {visible_linked.name} ➔",
                key=f"btn_tl_link_{ev.id}",
                on_click=goTo,
                args=(visible_linked.name,),
                width="stretch",
            )

        with st.container(border=True):
            badge = "🔒 Oyuncuya Gizli" if (dm_mode and ev.is_secret) else "🌐 Evren Tarihi"
            render_timeline_card_header(ev.title, date_label=ev.date_label, era=ev.era, extra_badge=badge)
            if ev.teaser:
                st.caption(ev.teaser)
            st.divider()
            st.markdown(renderLinks(ev.description, aliases) if ev.description else "_Detay metni henüz eklenmemiş._", unsafe_allow_html=True)
            if dm_mode and ev.dm_notes:
                st.warning("🤫 Gizli DM Arka Plan Notu")
                st.markdown(renderLinks(ev.dm_notes, aliases), unsafe_allow_html=True)

        if dm_mode:
            c_tog, c_del = st.columns(2)
            tog_lbl = "👁️ Oyunculara Aç" if ev.is_secret else "🔒 Oyunculara Gizle"
            if c_tog.button(tog_lbl, key=f"tl_tog_{ev.id}", width="stretch"):
                WorldManager.update_timeline_event(ev.id, is_secret=not ev.is_secret)
                st.rerun()
            if c_del.button("🗑️ Olayı Sil", key=f"del_tl_{ev.id}", width="stretch"):
                WorldManager.delete_timeline_event(ev.id)
                st.session_state.pop("tl_selected", None)
                st.rerun()

            with st.expander("✏️ Olayı Düzenle"):
                ent_opts = _get_entity_picker_options()
                cur_ent = next((x for x in ent_opts if x and x.id == ev.linked_entity_id), None)
                ent_idx = ent_opts.index(cur_ent) if cur_ent in ent_opts else 0

                with st.form(f"form_edit_tl_{ev.id}"):
                    c_ord, c_date, c_era = st.columns([1, 1.5, 1.5])
                    ed_order = c_ord.number_input("Sıra No", value=int(ev.sort_order or 0), step=10, key=f"ed_tl_ord_{ev.id}")
                    ed_date = c_date.text_input("Tarih Etiketi", value=ev.date_label or "", key=f"ed_tl_date_{ev.id}")
                    ed_era = c_era.text_input("Dönem (Era)", value=ev.era or "", key=f"ed_tl_era_{ev.id}")
                    ed_title = st.text_input("Olay Başlığı *", value=ev.title, key=f"ed_tl_title_{ev.id}")
                    ed_teaser = st.text_input("Kısa Özet (Çizelge Kutucuğu)", value=ev.teaser or "", key=f"ed_tl_teaser_{ev.id}")
                    ed_link = st.selectbox("Bağlı Wiki Sayfası (İsteğe Bağlı)", options=ent_opts, index=ent_idx, format_func=_format_entity_opt, key=f"ed_tl_link_{ev.id}")
                    ed_desc = st.text_area("Olay Sayfası Tam Metni", value=ev.description or "", key=f"ed_tl_desc_{ev.id}")
                    ed_dm = st.text_area("Gizli DM Notu", value=ev.dm_notes or "", key=f"ed_tl_dm_{ev.id}")
                    ed_sec = st.checkbox("Oyunculara gizle (Fog-of-War)", value=bool(ev.is_secret), key=f"ed_tl_sec_{ev.id}")
                    if st.form_submit_button("💾 Olayı Güncelle", type="primary"):
                        clean_title = ed_title.strip()
                        if not clean_title:
                            st.error("Başlık boş olamaz.")
                        else:
                            WorldManager.update_timeline_event(
                                ev.id,
                                sort_order=ed_order,
                                date_label=ed_date.strip(),
                                era=ed_era.strip(),
                                title=clean_title,
                                teaser=ed_teaser.strip(),
                                linked_entity_id=ed_link.id if ed_link else None,
                                description=ed_desc,
                                dm_notes=ed_dm,
                                is_secret=ed_sec,
                            )
                            st.rerun()
        return True

    if kind == "session":
        s = next((x for x in sessions if x.id == item_id), None)
        if not s:
            return False

        if st.button("← Zaman Çizelgesine Dön", key="btn_tl_back"):
            st.session_state.pop("tl_selected", None)
            st.rerun()

        with st.container(border=True):
            badge = ("🟢 Yayınlı Oturum" if s.is_published else "📝 Taslak Oturum") if dm_mode else "📖 Oturum"
            date_lbl = s.session_date or f"Session #{s.session_number}"
            render_timeline_card_header(s.title, date_label=date_lbl, era=f"Session {s.session_number}", extra_badge=badge)
            st.divider()
            st.markdown(renderLinks(s.summary_player, aliases) if s.summary_player else "_Özet henüz eklenmemiş._", unsafe_allow_html=True)
            if dm_mode and s.dm_notes:
                st.warning("🤫 DM Session Notları")
                st.markdown(renderLinks(s.dm_notes, aliases), unsafe_allow_html=True)
        return True

    return False


def _render_timeline_tab(sessions: list, aliases: dict, dm_mode: bool):
    """Sağ-sol zig-zag dikey zaman çizelgesi ve olay sayfası akışını yönetir."""
    events = WorldManager.get_timeline_events(include_secret=dm_mode)

    selected = st.session_state.get("tl_selected")
    if selected:
        if _render_timeline_detail(selected, events, sessions, aliases, dm_mode):
            return
        st.session_state.pop("tl_selected", None)

    if dm_mode:
        next_order = (max((int(e.sort_order or 0) for e in events), default=0) + 10) if events else 10
        with st.expander("➕ Zaman Çizelgesine Tarihsel Olay Ekle"):
            ent_opts = _get_entity_picker_options()
            with st.form("form_create_timeline", clear_on_submit=True):
                c_ord, c_date, c_era = st.columns([1, 1.5, 1.5])
                ev_order = c_ord.number_input(
                    "Sıra No",
                    value=next_order,
                    step=10,
                    help="Küçük sayılar zaman çizelgesinde daha yukarıda (daha eski) görünür; eksi değer verebilirsiniz.",
                )
                ev_date = c_date.text_input("Tarih / Çağ Etiketi", placeholder="Örn: Kayıp Çağ, Yıl -500")
                ev_era = c_era.text_input("Dönem (Era)", placeholder="Örn: Kadim Çağ")
                ev_title = st.text_input("Olay Başlığı *", placeholder="Örn: Büyük Mühürlerin Kuruluşu")
                ev_teaser = st.text_input(
                    "Kısa Özet (Çizelge Kutucuğu)",
                    placeholder="Kutucukta görünecek 1-2 cümlelik özet (boş bırakılırsa metinden kısaltılır).",
                )
                ev_link = st.selectbox("Bağlı Wiki Sayfası (İsteğe Bağlı)", options=ent_opts, format_func=_format_entity_opt)
                ev_desc = st.text_area("Olay Sayfası Tam Metni ([Karakter] ve [Mekan] linkleri çalışır)")
                ev_dm = st.text_area("Gizli DM Notu (Oyuncular görmez)")
                ev_sec = st.checkbox("Oyunculara gizle (Fog-of-War)", value=False)
                if st.form_submit_button("⏳ Olayı Çizelgeye Ekle", type="primary"):
                    clean_title = ev_title.strip()
                    if not clean_title:
                        st.error("Başlık boş olamaz.")
                    else:
                        WorldManager.create_timeline_event(
                            title=clean_title,
                            date_label=ev_date.strip(),
                            sort_order=ev_order,
                            era=ev_era.strip(),
                            teaser=ev_teaser.strip(),
                            linked_entity_id=ev_link.id if ev_link else None,
                            description=ev_desc,
                            dm_notes=ev_dm,
                            is_secret=ev_sec,
                        )
                        st.rerun()

    eras = list(dict.fromkeys(e.era.strip() for e in events if (e.era or "").strip()))
    c_kind, c_era = st.columns([2.2, 1])
    filter_kind = c_kind.radio(
        "Gösterim",
        options=["Tümü (Tarih + Oturumlar)", "Yalnızca Evren Tarihi", "Yalnızca Oturumlar"],
        horizontal=True,
        label_visibility="collapsed",
        key="tl_filter_kind",
    )
    era_choice = "Tüm Dönemler"
    if eras and filter_kind != "Yalnızca Oturumlar":
        era_choice = c_era.selectbox("Dönem Filtresi", ["Tüm Dönemler"] + eras, label_visibility="collapsed", key="tl_filter_era")

    timeline_items = []
    if filter_kind != "Yalnızca Oturumlar":
        for ev in events:
            if era_choice == "Tüm Dönemler" or (ev.era or "").strip() == era_choice:
                linked_name = ""
                if ev.linked_entity_id:
                    linked_ent = WorldManager.get_summary_by_id(ev.linked_entity_id)
                    if linked_ent and is_visible(linked_ent):
                        linked_name = linked_ent.name
                timeline_items.append(
                    {
                        "id": ev.id,
                        "kind": "event",
                        "date_label": ev.date_label or "",
                        "era": ev.era or "",
                        "title": ev.title,
                        "teaser": build_short_teaser(ev.teaser, ev.description),
                        "linked_name": linked_name,
                        "is_secret": bool(ev.is_secret),
                    }
                )

    if filter_kind != "Yalnızca Evren Tarihi":
        for s in sessions:
            timeline_items.append(
                {
                    "id": s.id,
                    "kind": "session",
                    "date_label": s.session_date or f"Session #{s.session_number}",
                    "era": f"Session {s.session_number}",
                    "title": s.title,
                    "teaser": build_short_teaser("", s.summary_player),
                    "linked_name": "",
                    "is_secret": not bool(s.is_published),
                }
            )

    if not timeline_items:
        st.info("Bu filtrede henüz zaman çizelgesi kaydı bulunmuyor.")
        return

    st.caption("💡 Herhangi bir kutucuğa tıklayarak o olayın detay sayfasını açabilirsiniz.")
    clicked = interactiveTimeline(timeline_items, key="universe_timeline")
    if clicked:
        st.session_state["tl_selected"] = clicked
        st.rerun()


def render_session_view():
    """Oturum Günlüğü ve Evren Zaman Çizelgesi sayfasını 2 sekme halinde çizer."""
    dm_mode = is_dm_mode()
    render_page_header(
        "Oturum Günlüğü & Zaman Çizelgesi",
        subtitle="Oynanan oturumlar ve evrenin kronolojik tarihçesi",
        page_key="sessions",
    )
    sessions = WorldManager.get_session(include_unpublished=dm_mode)
    raw_aliases = WikiLinker.buildAliasMap()
    aliases = {k: v for k, v in raw_aliases.items() if is_visible(v)}

    tab_sessions, tab_timeline = st.tabs(["📖 Oturumlar (Sessions)", "⏳ Zaman Çizelgesi (Timeline)"])
    with tab_sessions:
        _render_sessions_tab(sessions, aliases, dm_mode)
    with tab_timeline:
        _render_timeline_tab(sessions, aliases, dm_mode)
