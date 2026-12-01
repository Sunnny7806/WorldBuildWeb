import os
import re
from urllib.parse import quote
import streamlit as st

#BU KOD LİNKLERİ BİRBİRİNE BAĞLAMA GÖREVİNİ YAPIYOR.

# Dizinler
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_upload_dir() ->str:
    """Aktif olan evrenin upload klasorünü döner."""
    from database import get_active_universe
    from utils.universe import get_universe_dirs
    _, upload_dir = get_universe_dirs(get_active_universe())
    return upload_dir

# İkonlar ve Regex
LINK_RE = re.compile(r'\[([^\[\]|]+)(?:\|([^\[\]]+))?\]')
TYPE_ICONS = {
    "character": "🧙", 
    "item": "💎", 
    "location": "🏰",
    "god": "⚡",
    "district": "🍺",
    "faction": "🛡️",
    "monster": "🐉",
    "lore": "📖"
}

MATERIAL_ICONS = {
    "player": ":material/star:",
    "character": ":material/person:",
    "item": ":material/diamond:",
    "location": ":material/castle:",
    "god": ":material/bolt:",
    "district": ":material/storefront:",
    "faction": ":material/shield:",
    "monster": ":material/skull:",
    "lore": ":material/menu_book:",
}

TYPE_LABELS = {
    "character": "Karakter",
    "item": "Eşya",
    "location": "Şehir",
    "god": "Tanrı",
    "district": "Mekan",
    "faction": "Lonca",
    "monster": "Canavar",
    "lore": "Lore",
}

DM_PIN = "1234"
def is_dm_mode() -> bool:
    return st.session_state.get("is_dm",False)
def is_visible(entity) -> bool:
        if is_dm_mode(): return True 
        if not is_dm_mode() and (getattr(entity, "is_secret", False) or entity.entity_type == "monster"):
            return False
        return True

def goTo(name: str):
    """Belirtilen entity adına sahip sayfaya yönlendirir."""
    if not name or name == "__home__":
        st.query_params.pop("page", None)
        return
    st.query_params["page"] = name


def renderLinks(text: str, aliases_map: dict) -> str:
    """[Viladimir] veya [Viladimir|Varis] metinlerini aktif evreni koruyan tıklanabilir bağlantılara çevirir."""
    from database import get_active_universe
    active_u = get_active_universe()
    theme_mode = st.session_state.get("theme_mode", "parchment")

    def replace(match):
        target = match.group(1).strip()
        label = match.group(2) or target
        asil_isim = aliases_map.get(target.lower())
        if asil_isim:
            href = f'?page={quote(asil_isim.name)}'
            if active_u:
                href += f'&u={quote(active_u)}'
            if theme_mode == "dark":
                href += '&theme=dark'
            return f'<a href="{href}" target="_self">{label}</a>'
        return label
    return LINK_RE.sub(replace, text)


def getDetails(entity) -> dict:
    """Entity'nin türüne göre detay bilgilerini sözlük olarak döner."""
    from worldManager import WorldManager

    if entity.character:
        c = entity.character
        details = {
            "Tür": "⭐ Oyuncu (PC)" if getattr(c, 'is_player', False) else "🎭 NPC",
            "Irk": c.race,
            "Sınıf": c.char_class,
            "Seviye": str(getattr(c, 'level', 1) or 1),
            "Can (HP)": f"{getattr(c, 'hp_current', 10)} / {getattr(c, 'hp_max', 10)}",
            "Zırh (AC)": str(getattr(c, 'armor_class', 10) or 10),
            "Yönelim": c.alignment
        }
        if getattr(c, 'is_player', False) and getattr(c, 'player_name', ''):
            details["Oynayan"] = c.player_name
        f_ent = WorldManager.get_summary_by_id(c.faction_id)
        if f_ent and is_visible(f_ent):
            details["Bağlı Olduğu Lonca"] = f"{f_ent.name} ({c.faction_role})" if c.faction_role else f_ent.name
        return details
    
    if entity.item:
        i = entity.item
        details = {"Tür": i.item_type, "Nadirlik": i.rarity, "Değer": i.value, "Özellik": i.specialS}
        owner = WorldManager.get_summary_by_id(i.owner_id)
        if owner and is_visible(owner):
            details["Sahibi"] = owner.name
        loc = WorldManager.get_summary_by_id(i.location_id)
        if loc and is_visible(loc):
            details["Bulunduğu Yer"] = loc.name
        return details
    
    if entity.location:
        l = entity.location
        return {"Nüfus": l.population, "Din": l.religion, "İklim": l.climate, "Yönetici": l.ruler}
    
    if entity.god:
        g = entity.god
        return {"Yönelim": g.alignment, "Etki Alanı": g.domain, "Sembol": g.symbol}
    
    if entity.district:
        d = entity.district
        details = {"Mekan Türü": d.district_type, "Sahibi/Lideri": d.ruler_or_owner}
        parent = WorldManager.get_summary_by_id(d.parent_location_id)
        if parent and is_visible(parent):
            details["Bağlı Olduğu Şehir"] = parent.name
        return details
    
    if entity.faction:
        f = entity.faction
        return {"Lonca Türü": f.faction_type, "Lider": f.leader, "Merkez": f.headquarters, "Motto": f.motto, "Yönelim": f.alignment}

    if entity.monster:
        m = entity.monster
        return {
            "Zorluk (CR)": f"CR {m.cr}",
            "Tür & Boyut": f"{m.size} {m.monster_type}",
            "Zırh (AC)": str(m.armor_class or 10),
            "Can (HP)": f"{m.hp_max} HP",
            "Hız": m.speed or "30 ft"
        }

    if entity.lore:
        l = entity.lore
        return {
            "Kategori": l.category,
            "Dönem / Tarih": l.era
        }

    return {}
