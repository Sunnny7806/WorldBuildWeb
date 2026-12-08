import json
import streamlit as st
from worldManager import WorldManager
from utils.constants import goTo, is_dm_mode, is_visible
from utils.dice import get_modifier, format_modifier, roll_d20
from utils.dnd_materials import filter_materials, tr_sort_key


@st.fragment
def _render_ability_dice_roller(entity_id: str, stats_dict: dict):
    """6 yetenek zarı panelini sayfanın kalanını yenilemeden çalıştırır."""
    last_roll_key = f"last_roll_{entity_id}"
    st.markdown("##### 🎲 Yetenek Skorları & Kontrol Zarları")
    roll_box = st.empty()

    stat_cols = st.columns(6)
    stat_labels = [
        ("STR", "Kuvvet"), ("DEX", "Çeviklik"), ("CON", "Dayanıklılık"),
        ("INT", "Zekâ"), ("WIS", "Bilgelik"), ("CHA", "Karizma")
    ]

    for idx, (abbr, full_name) in enumerate(stat_labels):
        score = int(stats_dict.get(abbr, 10))
        mod_val = get_modifier(score)
        mod_str = format_modifier(score)

        with stat_cols[idx]:
            st.caption(f"**{abbr}**\n\n**{score}**", text_alignment="center")
            if st.button(f"🎲{mod_str}", key=f"roll_{abbr}_{entity_id}", width="stretch"):
                d20, total = roll_d20(bonus=mod_val)
                crit = " — 💥 KRİTİK BAŞARI (20)!" if d20 == 20 else (" — 💀 KRİTİK BAŞARISIZLIK (1)!" if d20 == 1 else "")
                st.session_state[last_roll_key] = f"🎲 **{full_name} ({abbr}) Kontrolü:** d20 (**{d20}**) {mod_str} = **{total}**{crit}"

    last_roll = st.session_state.get(last_roll_key)
    if last_roll:
        roll_box.info(last_roll)


def render_character_sheet(entity):
    """Karakter Kâğıdı (Stat Block), Canlı Can Barı ve Envanter sekmelerini render eder."""
    c = entity.character
    if not c:
        return

    st.divider()
    tab_sheet, tab_inv = st.tabs(["📊 Karakter Kâğıdı (Stat Block)", "🎒 Envanter (Çanta)"])

    with tab_sheet:
        # 1. Özet Metrikler
        with st.expander("Statlar ve Can",expanded=getattr(c, "is_player", False)):
            type_label = "⭐ Oyuncu (PC)" if getattr(c, 'is_player', False) else "🎭 NPC"
            if getattr(c, 'is_player', False) and getattr(c, 'player_name', ''):
                type_label += f" ({c.player_name})"
            st.markdown(f"**Seviye**: {getattr(c, 'level', 1) or 1}\n\n**Zırh Sınıfı**: {getattr(c, 'armor_class', 10) or 10}\n\n**Hız**: {getattr(c, 'speed', '30 ft') or '30 ft'}")
            
            # 2. Can (HP) Barı & Hızlı Butonlar
            hp_max = getattr(c, 'hp_max', 10) or 10
            hp_cur = getattr(c, 'hp_current', hp_max)
            if hp_cur is None:
                hp_cur = hp_max
            hp_ratio = max(0.0, min(1.0, hp_cur / max(1, hp_max)))
            st.progress(hp_ratio, text=f"❤️ Can Puanı: {hp_cur} / {hp_max} HP")

            hpc1, hpc2, hpc3 = st.columns([2,1,1], vertical_alignment="center")
            quantity = hpc1.number_input("Miktar Giriniz", min_value=0,key=f"hasar_miktari_kutusu_{entity.id}")
            if hpc2.button("Can Eksilt", key=f"hasar_btn_{entity.id}", width="stretch", type="primary"):
                WorldManager.update_character_hp(entity.id, 0-quantity)
                st.rerun()        
            if hpc2.button("Can Ekle", key=f"can_btn_{entity.id}", width="stretch"):
                WorldManager.update_character_hp(entity.id, quantity)       
                st.rerun()
            if hpc3.button("Tüm canı doldur", key=f"tüm_can__heal_btn_{entity.id}", width="stretch"):
                WorldManager.update_character_hp(entity.id, hp_max)       
                st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)

            # 3. 6 Yetenek Skoru & Zar Butonları (Fragment: sadece zar paneli yenilenir)
            default_stats = {"STR": 10, "DEX": 10, "CON": 10, "INT": 10, "WIS": 10, "CHA": 10}
            raw_stats = getattr(c, 'stats_json', '') or ''
            try:
                stats_dict = json.loads(raw_stats) if raw_stats else default_stats
            except Exception:
                stats_dict = default_stats

            _render_ability_dice_roller(entity.id, stats_dict)

            # 4. Büyüler ve Özel Yetenekler
            spells_content = getattr(c, 'spells_and_features', '')
            if spells_content:
                st.markdown("---")
                st.markdown("##### ✨ Büyüler & Özel Yetenekler")
                st.markdown(spells_content)

            # 5. Hızlı Düzenleme Paneli
            with st.expander("⚙️ Karakter Kâğıdını Düzenle (Statlar, Seviye, AC, Büyüler)"):
                ed_c1, ed_c2 = st.columns(2)
                ed_is_player = ed_c1.checkbox("⭐ Oyuncu Karakteri (PC)", value=getattr(c, 'is_player', False), key=f"ed_pc_{entity.id}")
                ed_player_name = ed_c2.text_input("Oyuncu Adı", value=getattr(c, 'player_name', '') or '', key=f"ed_pname_{entity.id}")

                ed_c3, ed_c4, ed_c5, ed_c6 = st.columns(4)
                ed_level = ed_c3.number_input("Seviye", min_value=1, max_value=20, value=getattr(c, 'level', 1) or 1, key=f"ed_lvl_{entity.id}")
                ed_hp_max = ed_c4.number_input("Max HP", min_value=1, value=hp_max, key=f"ed_hpmax_{entity.id}")
                ed_ac = ed_c5.number_input("AC", min_value=1, value=getattr(c, 'armor_class', 10) or 10, key=f"ed_ac_{entity.id}")
                ed_speed = ed_c6.text_input("Hız", value=getattr(c, 'speed', '30 ft') or '30 ft', key=f"ed_spd_{entity.id}")

                st.markdown("###### Yetenek Skorları:")
                es1, es2, es3, es4, es5, es6 = st.columns(6)
                n_str = es1.number_input("STR", min_value=1, max_value=30, value=int(stats_dict.get("STR", 10)), key=f"ed_str_{entity.id}")
                n_dex = es2.number_input("DEX", min_value=1, max_value=30, value=int(stats_dict.get("DEX", 10)), key=f"ed_dex_{entity.id}")
                n_con = es3.number_input("CON", min_value=1, max_value=30, value=int(stats_dict.get("CON", 10)), key=f"ed_con_{entity.id}")
                n_int = es4.number_input("INT", min_value=1, max_value=30, value=int(stats_dict.get("INT", 10)), key=f"ed_int_{entity.id}")
                n_wis = es5.number_input("WIS", min_value=1, max_value=30, value=int(stats_dict.get("WIS", 10)), key=f"ed_wis_{entity.id}")
                n_cha = es6.number_input("CHA", min_value=1, max_value=30, value=int(stats_dict.get("CHA", 10)), key=f"ed_cha_{entity.id}")

                ed_spells = st.text_area("Büyüler & Özel Yetenekler", value=spells_content or '', height=100, key=f"ed_spells_{entity.id}")

                if st.button("💾 Karakter Kâğıdını Kaydet", key=f"btn_save_sheet_{entity.id}", type="primary", width="stretch"):
                    new_stats_json = json.dumps({
                        "STR": int(n_str), "DEX": int(n_dex), "CON": int(n_con),
                        "INT": int(n_int), "WIS": int(n_wis), "CHA": int(n_cha)
                    })
                    WorldManager.updateEntity(
                        entity.id,
                        is_player=ed_is_player,
                        player_name=ed_player_name,
                        level=int(ed_level),
                        hp_max=int(ed_hp_max),
                        armor_class=int(ed_ac),
                        speed=ed_speed,
                        stats_json=new_stats_json,
                        spells_and_features=ed_spells
                    )
                    st.success("Karakter kâğıdı başarıyla güncellendi!")
                    st.rerun()

    with tab_inv:
        st.subheader("🎒 Envanter (Taşıdığı Eşyalar)")
        inventory = [i for i in WorldManager.get_character_inventory(entity.id) if is_visible(i)]
        if inventory:
            for item in inventory:
                st.button(f"💎 {item.name}", key=f"inv_{item.id}", on_click=goTo, args=(item.name,))
        else:
            st.caption("Bu karakterin üzerinde kayıtlı bir eşya yok.")

        # Karakterin Çantasına Hızlı Eşya Koyma
        if is_dm_mode():    
            with st.expander("➕ Çantaya Eşya Ekle / Devret"):
                all_items = WorldManager.get_all_items()
                available_items = [it for it in all_items if not it.item or it.item.owner_id != entity.id]
                if available_items:
                    c_it1, c_it2 = st.columns([3, 1], vertical_alignment="bottom")
                    chosen_item = c_it1.selectbox(
                        "Eşya Seç:", 
                        options=available_items, 
                        format_func=lambda x: x.name, 
                        key=f"give_item_{entity.id}"
                    )
                    if c_it2.button("🎒 Çantaya Ver", key=f"btn_give_{entity.id}", width="stretch"):
                        WorldManager.updateEntity(chosen_item.id, owner_id=entity.id, location_id=None)
                        st.success(f"{chosen_item.name} çantaya eklendi!")
                        st.rerun()
                else:
                    st.caption("Verilebilecek başka eşya bulunmuyor.")

        st.divider()
        st.subheader("🧪 Bileşen ve Materyal Kesesi")
        pouch = sorted(WorldManager.get_character_pouch(entity.id), key=lambda m: tr_sort_key(m.name))
        if not pouch:st.caption("Herhangi bir materyal mevcut değil.")
        else:
            for item in pouch:
                m1,m2,m3,m4 = st.columns([3,0.7,0.7,0.8],vertical_alignment="center")
                m1.markdown(f"**{item.name}** - ({item.qty} {item.unit})")
                if item.description:
                    m1.caption(f"{item.category} - {item.description}")
                else:m1.caption(item.category)
                if m2.button("-",key=f"pouch_dec_{entity.id}_{item.material_id}",width="stretch"):
                    WorldManager.adjust_pouch_qty(entity.id,item.material_id,-1)
                    st.rerun()
                if m3.button("+",key=f"pouch_inc_{entity.id}_{item.material_id}",width="stretch"):
                    WorldManager.adjust_pouch_qty(entity.id,item.material_id,+1)
                    st.rerun()
                if m4.button("Sil",key=f"pouch_del_{entity.id}_{item.material_id}",width="stretch"):
                    WorldManager.remove_pouch_item(entity.id,item.material_id)
                    st.rerun()
        catalog = WorldManager.get_materials()
        if not catalog: st.info("DM henüz bir materyal tanımlamamış.")
        else:
            s1, s_btn, s2 = st.columns([2.2, 0.7, 1.3], vertical_alignment="bottom")
            pouch_query = s1.text_input(
                "🔎 Materyal veya Büyü Ara",
                placeholder="Örn: Elmas, 300 gp, Revivify, İnci...",
                key=f"pouch_search_{entity.id}",
            )
            s_btn.button("🔎 Ara", key=f"pouch_search_btn_{entity.id}", width="stretch")
            cats = sorted({m.category for m in catalog if m.category}, key=tr_sort_key)
            pouch_cat = s2.selectbox("Kategori", options=["Tümü"] + cats, key=f"pouch_cat_{entity.id}")
            filtered_catalog = filter_materials(catalog, pouch_query, pouch_cat)
            st.caption(f"Bulunan: {len(filtered_catalog)} / {len(catalog)} materyal (A–Z)")

            if not filtered_catalog:
                st.caption("Aramanızla eşleşen materyal bulunamadı.")
            else:
                p1, p2, p3 = st.columns([3, 1, 1.3], vertical_alignment="bottom")
                chosen = p1.selectbox("Materyal", filtered_catalog, format_func=lambda m: f"{m.name} ({m.category}) - {m.unit}", key=f"pouch_sel_{entity.id}")
                qty = p2.number_input("Adet", min_value=1, value=1, step=1, key=f"pouch_qty_{entity.id}")
                if p3.button("Keseye Ekle", key=f"pouch_add_{entity.id}", width="stretch"):
                    WorldManager.adjust_pouch_qty(entity.id, chosen.id, int(qty))
                    st.rerun()
                if getattr(chosen, "description", ""):
                    st.caption(f"📜 {chosen.description}")
