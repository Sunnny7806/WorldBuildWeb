import os
import json
import streamlit as st
from worldManager import WorldManager
from backlinks import BacklinkManager, WikiLinker
from utils.constants import MATERIAL_ICONS, goTo, renderLinks, getDetails, is_dm_mode, is_visible
from utils.media import saveUploadedImage
from utils.theme import render_entity_header


# Modüler alt bileşenler
from components.character_sheet import render_character_sheet
from components.monster_stat_block import render_monster_stat_block
from components.faction_view import render_faction_view
from components.inventory_view import render_district_inventory, render_item_transfer
from components.city_map import render_city_map
from components.dungeon_map import render_district_map

def render_entity_detail_view(name: str):
    """Bir varlığın detay sayfasını, düzenleme modunu ve ilgili alt bileşenlerini çizer."""
    entity = WorldManager.getEntityByName(name)
    dm_mode = is_dm_mode()   
    if not entity:
        st.error(f"'{name}' adında bir sayfa yok.")
        return
    if not is_visible(entity):
        st.error("Bu sayfayı daha göremezsin. DM ine neyi merak ettiğini ilettim ona sana anlatır.")
        return 

    vis = WorldManager.get_visibility_flags(entity)
    render_entity_header(entity, show_aliases=bool(dm_mode or vis["show_details"]))

    left, right = st.columns([2.5, 1])

    # SAĞ SÜTUN: Portre + Temel Bilgiler + Alt Mekanlar + Bağlantılar
    with right:
        img_path = getattr(entity, 'image_path', '')
        if img_path and os.path.exists(img_path):
            st.image(img_path, width="stretch")
            st.markdown("<hr style='margin: 10px 0;'>", unsafe_allow_html=True)

        if dm_mode or vis["show_details"]:
            st.subheader("Bilgiler")
            for label, value in getDetails(entity).items():
                if value:
                    st.markdown(f"**{label}:** {value}")
        else:
            st.caption("Henüz bir bilgi bulunmamaktadır.")

        if dm_mode or vis["show_connections"]:
            # Eğer bu bir District ise bağlı olduğu Şehir butonu:
            if entity.district and entity.district.parent_location_id:
                parent_loc = WorldManager.get_summary_by_id(entity.district.parent_location_id)
                if parent_loc and is_visible(parent_loc):
                    st.subheader("Bağlı Olduğu Şehir")
                    st.button(parent_loc.name, icon=MATERIAL_ICONS["location"], key="btn_parent_loc", on_click=goTo, args=(parent_loc.name,))

            # Eğer bu bir Karakter ise ve bir loncaya bağlıysa:
            if entity.character and entity.character.faction_id:
                parent_faction = WorldManager.get_summary_by_id(entity.character.faction_id)
                if parent_faction and is_visible(parent_faction):
                    st.subheader("Bağlı Olduğu Lonca")
                    st.button(parent_faction.name, icon=MATERIAL_ICONS["faction"], key="btn_char_faction", on_click=goTo, args=(parent_faction.name,), width="stretch")

            # Eğer bu bir Şehir ise içindeki mekanların butonları:
            if entity.location:
                sub_districts = [d for d in WorldManager.getDistrictsOfLocation(entity.id) if is_visible(d)]
                if sub_districts:
                    st.subheader("Bölgeler & Mekanlar")
                    for dist in sub_districts:
                        st.button(dist.name, icon=MATERIAL_ICONS["district"], key=f"dist_{dist.id}", on_click=goTo, args=(dist.name,))

            st.subheader("Bu sayfaya bağlantılar")
            raw_backlinks = BacklinkManager.getBacklinks(entity.id)
            backlinks = [b for b in raw_backlinks if is_visible(b)]
            if not backlinks:
                st.caption("Henüz yok.")
            for b in backlinks:
                st.button(b.name, key=f"bl_{b.id}", on_click=goTo, args=(b.name,))
        else:
            st.caption("Bağlantılar henüz keşfedilmedi.")

        if entity.entity_type != "monster" and st.button(
            "Ağda Gör (Evren Atlası)",
            icon=":material/hub:",
            key=f"graph_focus_{entity.id}",
            help="Bu kartı Evren Atlası üzerinde odakla",
            width="stretch",
        ):
            st.query_params.pop("page", None)
            st.query_params.pop("sid", None)
            st.query_params["focus"] = entity.id
            st.rerun()

    # SOL SÜTUN: İçerik / Düzenleme ve Modüler Alt Bileşenler
    with left:
        if dm_mode and st.toggle("✏️ Düzenle", key=f"edit_{entity.id}"):
            newname = st.text_area("İsim",value=entity.name or "", height=20)
            newaliaes = st.text_area("Takma Adlar",value=entity.aliases or "", height=20)
            newText = st.text_area("İçerik", value=entity.content_md or "", height=300)

            st.markdown("##### 🖼️ Görsel Ayarları")
            new_img = st.file_uploader(
                "Görseli Değiştir / Yükle",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"upload_edit_{entity.id}"
            )
            remove_img = False
            if getattr(entity, 'image_path', ''):
                remove_img = st.checkbox("Mevcut resmi kaldır", key=f"rm_{entity.id}")

            if st.button("💾 Kaydet"):
                WorldManager.updateEntity(entity.id, name=newname, aliases=newaliaes)
                BacklinkManager.saveContent(entity.id, newText)
                st.query_params["page"] = newname
                if new_img:
                    saved_path = saveUploadedImage(new_img)
                    WorldManager.updateEntity(entity.id, image_path=saved_path)
                elif remove_img:
                    WorldManager.updateEntity(entity.id, image_path="")
                st.rerun()
        else:
            raw_aliases = WikiLinker.buildAliasMap()
            aliases = {k: v for k, v in raw_aliases.items() if is_visible(v)}
            if dm_mode or vis["show_content"]:
                content = entity.content_md or "_Bu sayfa henüz boş._"
                st.markdown(renderLinks(content, aliases), unsafe_allow_html=True)
            elif (getattr(entity,"player_content_md", "")or "").strip():
                content = entity.player_content_md or "_Bu sayfa henüz boş._"
                st.markdown(renderLinks(content, aliases), unsafe_allow_html=True)
            else:
                st.info("Bu varlık hakkında henüz keşfedilmiş bir info yok.")

        if dm_mode:
            if getattr(entity, "is_secret",False):
                st.info("Bu sayfa oyunculara gizli.")
            secret_text = getattr(entity, "secret_notes", "") or ""
            if secret_text:
                st.warning(f"🤫 **DM Notları:**\n\n{secret_text}")
            with st.expander("DM Notlarını ve Gizliliği Düzenle"):
                is_secret_chk = st.checkbox("Bu sayfayı oyunculara tamamen gizle.",value=bool(getattr(entity,"is_secret",False)),key=f"sec_chk_{entity.id}")
                is_secret_text = st.text_area("Gizli DM Notları",value=secret_text,key=f"sec_txt_{entity.id}")
                if st.button("💾 Sırları Kaydet",key=f"btn_save_sec_{entity.id}"):
                    WorldManager.updateEntity(entity.id, is_secret = is_secret_chk, secret_notes = is_secret_text)
                    st.rerun()
            if not getattr(entity, "is_secret", False):
                if not any(vis.values()) and not (getattr(entity,"player_content_md", "") or "").strip():
                    st.caption("Oyuncular şu anda kartın yanlızca ismini ve resmini görebilir.")
            with st.expander("Oyuncu Görünürlüğü"):
                f_content = st.checkbox("Tüm içeriği göster.",value=vis["show_content"],key=f"vis_content_{entity.id}")
                f_details = st.checkbox("Sağ sütundaki özet bilgileri göster",value=vis["show_details"],key=f"vis_details_{entity.id}")
                f_connection = st.checkbox("Bağlantıları göster.",value=vis["show_connections"],key=f"vis_connections_{entity.id}")
                f_subs = st.checkbox("Alt Panelleri göster.(Envanter,Harita,Üyeler)",value=vis["show_subcomponents"],key=f"vis_subcomponents_{entity.id}")
                p_txt_key = f"player_txt_{entity.id}"
                if p_txt_key not in st.session_state:
                    st.session_state[p_txt_key] = getattr(entity,"player_content_md") or ""
                if st.button("DM metnini buraya kopyala",key=f"copy_dm_{entity.id}"):
                    st.session_state[p_txt_key] = entity.content_md or ""
                    st.rerun()
                new_player_md = st.text_area("Oyunculara Özel Metin (Tam içerik kapalıyken buradaki not gözükür.)",key=p_txt_key,height=150)
                if st.button("💾 Görünürlüğü Kaydet", key=f"but_save_vis_{entity.id}",type="primary"):
                    visibility = {"show_content":f_content, "show_details":f_details, "show_connections":f_connection, "show_subcomponents":f_subs}
                    WorldManager.updateEntity(entity.id,player_content_md=new_player_md,player_visibility_json=json.dumps(visibility))
                    st.rerun()



        if dm_mode or vis["show_subcomponents"]:
            # 👥 Lonca (Faction) Özel Görünümü & Kadro Jeneratörü
            if entity.faction:
                render_faction_view(entity)

            # 📊 Karakter Kâğıdı (Character Sheet) & Canlı Envanter
            if entity.character:
                render_character_sheet(entity)

            # 📦 Mekan/Dükkan Envanteri (Bulunan / Satılan Eşyalar) & 🗺️ Tek Katlı Kat Planı / Zindan Haritası
            if entity.district:
                render_district_inventory(entity)
                render_district_map(entity)

            # 🔄 Eşya Sahipliği ve Mekan Yönetimi
            if entity.item:
                render_item_transfer(entity)

            # 🐉 Canavar Stat Bloğu & Sahneye Sürme
            if entity.monster:
                render_monster_stat_block(entity)

            # 🗺️ Şehir Haritası (Eğer sayfa bir Şehir ise)
            if entity.location:
                render_city_map(entity)
        if dm_mode:
            with st.expander("🗑️ Sayfayı sil"):
                st.warning("Bu işlem geri alınamaz.")
                if st.button("Evet, sil", type="primary"):
                    WorldManager.deleteEntity(entity.id)
                    st.query_params.pop("page", None)
                    st.rerun()
