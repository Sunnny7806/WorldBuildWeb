import copy
import json
import time
import threading
from sqlalchemy import or_
from types import SimpleNamespace
import streamlit as st
from database import get_db, get_active_universe, Entity, Character, Item, Location, EntityLink, God, District,MapPin, Faction, Monster, Lore, EncounterState, SessionLog, Material, AudioState, TimelineEvent
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
# Tüm alt tabloları tek seferde yüklemek için merkezi ilişki listesi:
ENTITY_LOAD_OPTIONS = [
    joinedload(Entity.character),
    joinedload(Entity.item),
    joinedload(Entity.location),
    joinedload(Entity.god),
    joinedload(Entity.district),
    joinedload(Entity.faction),
    joinedload(Entity.monster),
    joinedload(Entity.lore)
]

DEFAULT_VISIBILITY_FLAGS = {
    "show_content": False,
    "show_details": False,
    "show_connections": False,
    "show_subcomponents": False,
}

@st.cache_data(ttl=300, show_spinner=False)
def _cached_entity_summaries(universe_name: str) -> list[dict]:
    """Sol menü, sayaçlar ve link haritası için sade varlık özetlerini önbellekler."""
    with get_db(universe_name) as db:
        rows = (
            db.query(
                Entity.id,
                Entity.name,
                Entity.aliases,
                Entity.entity_type,
                Entity.is_secret,
                Character.is_player,
                Entity.player_content_md,
                Entity.player_visibility_json,
            )
            .outerjoin(Character, Character.entity_id == Entity.id)
            .all()
        )
        return [
            {
                "id": r[0],
                "name": r[1],
                "aliases": r[2] or "",
                "entity_type": r[3],
                "is_secret": bool(r[4]),
                "is_player": bool(r[5]) if r[5] is not None else False,
                "has_player_info": bool((r[6] or "").strip()) or ('true' in (r[7] or '').lower())
            }
            for r in rows
        ]

@st.cache_data(ttl=300, show_spinner=False)
def _cached_session(universe_name:str, include_unpublished:bool) -> list[dict]:
    with get_db(universe_name) as db:
        query = db.query(SessionLog)
        if not include_unpublished:
            query = query.filter(SessionLog.is_published == True)
        rows = query.order_by(SessionLog.session_number.asc(),SessionLog.created_at.asc()).all()
        return [
            {
                "id": s.id,
                "session_number": s.session_number,
                "title" : s.title,
                "session_date" : s.session_date or "",
                "summary_player" : s.summary_player or "",
                "dm_notes" : s.dm_notes or "",
                "is_published" : bool(s.is_published),
                "created_at" : s.created_at.isoformat() if s.created_at else "",
            }
            for s in rows
        ]

@st.cache_data(ttl=300, show_spinner=False)
def _cached_timeline_events(universe_name: str, include_secret: bool) -> list[dict]:
    """Tarihsel zaman çizelgesi olaylarını kronolojik sırada önbellekler."""
    with get_db(universe_name) as db:
        query = db.query(TimelineEvent)
        if not include_secret:
            query = query.filter(TimelineEvent.is_secret.is_not(True))
        rows = query.order_by(TimelineEvent.sort_order.asc(), TimelineEvent.created_at.asc()).all()
        return [
            {
                "id": ev.id,
                "sort_order": int(ev.sort_order or 0),
                "date_label": ev.date_label or "",
                "era": ev.era or "",
                "title": ev.title,
                "teaser": ev.teaser or "",
                "description": ev.description or "",
                "dm_notes": ev.dm_notes or "",
                "linked_entity_id": ev.linked_entity_id,
                "is_secret": bool(ev.is_secret),
                "created_at": ev.created_at.isoformat() if ev.created_at else "",
            }
            for ev in rows
        ]

@st.cache_data(ttl=300, show_spinner=False)
def _cached_map_pins(universe_name: str, map_type: str, location_id: str | None, include_secret: bool) -> list[tuple[dict, dict | None]]:
    """Harita pinlerini düz veri olarak önbellekler."""
    with get_db(universe_name) as db:
        query = db.query(MapPin, Entity).outerjoin(Entity, Entity.id == MapPin.target_entity_id)
        if not include_secret:
            query = query.filter(
                MapPin.is_secret.is_not(True),
                Entity.is_secret.is_not(True),
                or_(Entity.id.is_(None), Entity.entity_type != "monster"),
            )
        if map_type == "world":
            query = query.filter(MapPin.map_type == "world")
        else:
            query = query.filter(MapPin.map_type == map_type, MapPin.location_id == location_id)
        return [
            (
                {
                    "id": p.id,
                    "x": p.x,
                    "y": p.y,
                    "label": p.label or "",
                    "pin_kind": p.pin_kind or "entity",
                    "note_text": p.note_text or "",
                    "image_path": p.image_path or "",
                    "is_secret": bool(p.is_secret),
                    "target_entity_id": p.target_entity_id,
                },
                {"name": e.name, "entity_type": e.entity_type, "is_secret": bool(e.is_secret)} if e else None,
            )
            for p, e in query.all()
        ]

@st.cache_data(ttl=300, show_spinner=False)
def _cached_encounter(universe_name: str) -> dict:
    """Aktif savaş durumunu önbellekten okur."""
    with get_db(universe_name) as db:
        encounter = db.query(EncounterState).filter(EncounterState.id == 1).first()
        if not encounter:
            return {"is_active": False, "round": 1, "turn_idx": 0, "combatants": [], "last_roll": ""}
        combat = json.loads(encounter.combatants_json or "[]")
        return {
            "is_active": encounter.is_active,
            "round": encounter.round_num,
            "turn_idx": encounter.turn_idx,
            "combatants": combat,
            "last_roll": encounter.last_roll or "",
        }

@st.cache_data(ttl=300, show_spinner=False)
def _cached_backlinks(universe_name: str, entity_id: str) -> list[dict]:
    """Bir sayfaya verilen backlink özetlerini önbellekler."""
    with get_db(universe_name) as db:
        rows = (
            db.query(Entity.id, Entity.name, Entity.entity_type, Entity.is_secret)
            .join(EntityLink, EntityLink.source_id == Entity.id)
            .filter(EntityLink.target_id == entity_id)
            .all()
        )
        return [
            {"id": r[0], "name": r[1], "entity_type": r[2], "is_secret": bool(r[3])}
            for r in rows
        ]

@st.cache_data(ttl=300, show_spinner=False)
def _cached_materials(universe_name: str) -> list[dict]:
    from utils.dnd_materials import tr_sort_key

    with get_db(universe_name) as db:
        rows = db.query(Material).all()
        items = [
            {"id": f.id, "name": f.name, "category": f.category or "Genel", "unit": f.unit or "adet", "description": f.description or ""}
            for f in rows
        ]
        return sorted(items, key=lambda f: tr_sort_key(f["name"]))

@st.cache_data(ttl=300, show_spinner=False)
def _cached_audio_state(universe_name: str) -> dict:
    with get_db(universe_name) as db:
        row = db.query(AudioState).filter(AudioState.id == 1).first()
        if not row:
            return {"is_playing":False, "track_path": "", "updated_at": ""}
        else:
            return {"is_playing":bool(row.is_playing), "track_path": row.track_path or "", "updated_at": row.updated_at or ""}


def _parse_vis_dict(raw_json: str) -> dict:
    """Oyuncu görünürlük JSON metnini güvenli biçimde varsayılan anahtarlarla birleştirir."""
    flags = dict(DEFAULT_VISIBILITY_FLAGS)
    if raw_json:
        try:
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict):
                for k in flags:
                    if k in parsed:
                        flags[k] = bool(parsed[k])
        except Exception:
            pass
    return flags


def _extract_target_ids(text: str, name_map: dict[str, str], source_id: str | None = None) -> set[str]:
    """Metindeki [Varlık|Takma] bağlantılarından eşleşen hedef Entity ID kümesini çıkarır."""
    from utils.constants import LINK_RE

    hits = set()
    for target_name, _ in LINK_RE.findall(text or ""):
        tid = name_map.get(target_name.strip().lower())
        if tid and tid != source_id:
            hits.add(tid)
    return hits


def _build_entity_subtitles(e) -> tuple[str, str]:
    """DM ve Oyuncu görünümleri için (dm_subtitle, player_subtitle) üretir."""
    if e.character:
        c = e.character
        role_lbl = "Oyuncu (PC)" if getattr(c, "is_player", False) else "NPC"
        full = " · ".join(p for p in (c.race, f"{c.char_class} Sv.{getattr(c, 'level', 1) or 1}".strip()) if p).strip()
        return (full or role_lbl), role_lbl
    if e.item:
        i = e.item
        full = " · ".join(p for p in (i.item_type, i.rarity) if p)
        return (full or "Eşya"), "Eşya"
    if e.location:
        l = e.location
        full = " · ".join(p for p in (l.ruler, l.climate) if p)
        return (full or "Şehir"), "Şehir"
    if e.district:
        d = e.district
        return (d.district_type or "Mekan"), "Mekan"
    if e.faction:
        f = e.faction
        return (f.faction_type or "Lonca"), "Lonca"
    if e.god:
        g = e.god
        return (g.domain or "Tanrı"), "Tanrı"
    if e.lore:
        lo = e.lore
        full = " · ".join(p for p in (lo.category, lo.era) if p)
        return (full or "Lore"), "Lore"
    if e.monster:
        m = e.monster
        full = f"CR {m.cr} · {m.monster_type}".strip(" ·")
        return (full or "Canavar"), "Canavar"
    return "Kayıt", "Kayıt"


@st.cache_data(ttl=300, show_spinner=False)
def _cached_graph_data(universe_name: str) -> dict:
    """Evrenin tüm varlık, oturum ve bağlantı ağını Fog-of-War meta verileriyle önbellekler."""
    from components.timeline import build_short_teaser

    with get_db(universe_name) as db:
        entities = db.query(Entity).options(*ENTITY_LOAD_OPTIONS).all()
        links = db.query(EntityLink).all()
        sessions = db.query(SessionLog).order_by(SessionLog.session_number.asc()).all()

        by_id = {e.id: e for e in entities}
        name_map = {e.name.strip().lower(): e.id for e in entities if e.name}

        nodes = []
        raw_edges = []

        for e in entities:
            is_pc = bool(e.character and getattr(e.character, "is_player", False))
            type_key = "player" if is_pc else e.entity_type
            is_secret_node = bool(e.is_secret) or (e.entity_type == "monster")
            vis = _parse_vis_dict(getattr(e, "player_visibility_json", ""))
            dm_sub, base_sub = _build_entity_subtitles(e)
            player_sub = dm_sub if vis["show_details"] else base_sub

            dm_excerpt = build_short_teaser("", e.content_md or "", max_len=145)
            if vis["show_content"]:
                player_excerpt = dm_excerpt
            elif (e.player_content_md or "").strip():
                player_excerpt = build_short_teaser("", e.player_content_md or "", max_len=145)
            else:
                player_excerpt = "Bu kartın içeriği henüz oyunculara açılmamış."

            nodes.append({
                "id": e.id,
                "kind": "entity",
                "name": e.name,
                "type_key": type_key,
                "is_secret": is_secret_node,
                "is_locked": (not is_secret_node) and (not vis["show_content"]),
                "nav_target": e.name,
                "sid": "",
                "dm_subtitle": dm_sub,
                "player_subtitle": player_sub,
                "dm_excerpt": dm_excerpt,
                "player_excerpt": player_excerpt,
            })

            # Metin kaynaklı bağlantılar (Oyuncu modunda yalnızca açık metin veya player_content_md taranır)
            if not is_secret_node:
                p_text = e.content_md if vis["show_content"] else (e.player_content_md or "")
                for tid in _extract_target_ids(p_text, name_map, e.id):
                    raw_edges.append({"source": e.id, "target": tid, "kind": "link", "label": "", "player_safe": True})

            for tid in _extract_target_ids(getattr(e, "secret_notes", ""), name_map, e.id):
                raw_edges.append({"source": e.id, "target": tid, "kind": "link", "label": "DM Sır", "player_safe": False})

            # İlişkisel FK bağları (Sahip, Üye, Bölge, Konum)
            if e.character and e.character.faction_id in by_id:
                fid = e.character.faction_id
                f_vis = _parse_vis_dict(getattr(by_id[fid], "player_visibility_json", ""))
                role_lbl = (e.character.faction_role or "").strip() or "Üye"
                p_safe = (
                    (not is_secret_node)
                    and (vis["show_details"] or vis["show_connections"])
                    and (not by_id[fid].is_secret)
                ) or bool(f_vis["show_subcomponents"])
                raw_edges.append({"source": e.id, "target": fid, "kind": "relation", "label": role_lbl, "player_safe": p_safe})

            if e.item:
                if e.item.owner_id in by_id:
                    oid = e.item.owner_id
                    o_ent = by_id[oid]
                    o_vis = _parse_vis_dict(getattr(o_ent, "player_visibility_json", ""))
                    p_safe = (
                        (not is_secret_node)
                        and (not o_ent.is_secret)
                        and (vis["show_details"] or vis["show_connections"] or o_vis["show_subcomponents"])
                    )
                    raw_edges.append({"source": e.id, "target": oid, "kind": "relation", "label": "Sahibi", "player_safe": p_safe})

                if e.item.location_id in by_id:
                    lid = e.item.location_id
                    l_ent = by_id[lid]
                    p_safe = (not is_secret_node) and (not l_ent.is_secret) and (vis["show_details"] or vis["show_connections"])
                    raw_edges.append({"source": e.id, "target": lid, "kind": "relation", "label": "Konum", "player_safe": p_safe})

            if e.district and e.district.parent_location_id in by_id:
                pid = e.district.parent_location_id
                p_ent = by_id[pid]
                p_vis = _parse_vis_dict(getattr(p_ent, "player_visibility_json", ""))
                p_safe = (not is_secret_node) and (not p_ent.is_secret) and (vis["show_connections"] or p_vis["show_connections"])
                raw_edges.append({"source": e.id, "target": pid, "kind": "relation", "label": "Bölge", "player_safe": p_safe})

        for lnk in links:
            if lnk.source_id in by_id and lnk.target_id in by_id and lnk.source_id != lnk.target_id:
                raw_edges.append({"source": lnk.source_id, "target": lnk.target_id, "kind": "link", "label": "", "player_safe": False})

        for s in sessions:
            s_node_id = f"session:{s.id}"
            s_label = f"Session {s.session_number}: {s.title}"
            s_sub = s.session_date or f"{s.session_number}. Oturum"
            s_excerpt = build_short_teaser("", s.summary_player or "", max_len=145) or "Oturum özeti henüz yazılmamış."
            nodes.append({
                "id": s_node_id,
                "kind": "session",
                "name": s_label,
                "type_key": "session",
                "is_secret": not bool(s.is_published),
                "is_locked": not bool(s.is_published),
                "nav_target": "__sessions__",
                "sid": s.id,
                "dm_subtitle": f"{s_sub}{' · Taslak' if not s.is_published else ''}",
                "player_subtitle": s_sub,
                "dm_excerpt": s_excerpt,
                "player_excerpt": s_excerpt,
            })

            if s.is_published:
                for tid in _extract_target_ids(s.summary_player or "", name_map):
                    raw_edges.append({"source": s_node_id, "target": tid, "kind": "session", "label": "Oturum", "player_safe": True})

            dm_s_targets = _extract_target_ids((s.summary_player or "") + "\n" + (s.dm_notes or ""), name_map)
            for tid in dm_s_targets:
                raw_edges.append({"source": s_node_id, "target": tid, "kind": "session", "label": "Oturum", "player_safe": False})

        return {"nodes": nodes, "edges": raw_edges}

@st.cache_resource
def _get_roll_store() -> dict:
    return {"lock": threading.Lock(), "roll": None}
    
#EKLEME ÇIKARTMA GİBİ BİR ÇOK FONKSİYONU BARINDIRAN BACKEND İN BULUNDUĞU KOD.

class WorldManager:
    @staticmethod
    def clear_cache():
        """Yazma işlemlerinden sonra okuma önbelleklerini temizler."""
        _cached_entity_summaries.clear()
        _cached_map_pins.clear()
        _cached_encounter.clear()
        _cached_backlinks.clear()
        _cached_session.clear()
        _cached_timeline_events.clear()
        _cached_audio_state.clear()
        _cached_materials.clear()
        _cached_graph_data.clear()

    @staticmethod
    def _auto_link_fields(fields: dict, keys: tuple[str, ...]):
        """Belirtilen metin alanlarına WikiLinker.autoLink uygular."""
        from linker import WikiLinker
        for key in keys:
            if key in fields:
                fields[key] = WikiLinker.autoLink(fields[key] or "")

    @staticmethod
    def _update_record(model_cls, record_id: str, link_fields: tuple[str, ...] = (), auto_link: bool = True, **fields):
        """Verilen tablo kaydını günceller ve önbelleği temizler."""
        if auto_link and link_fields:
            WorldManager._auto_link_fields(fields, link_fields)
        with get_db() as db:
            row = db.query(model_cls).filter(model_cls.id == record_id).first()
            if not row:
                return None
            for key, value in fields.items():
                if hasattr(row, key):
                    setattr(row, key, value)
            db.flush()
            db.refresh(row)
            WorldManager.clear_cache()
            return row

    @staticmethod
    def _delete_record(model_cls, record_id: str) -> bool:
        """Verilen tablo kaydını siler ve önbelleği temizler."""
        with get_db() as db:
            row = db.query(model_cls).filter(model_cls.id == record_id).first()
            if not row:
                return False
            db.delete(row)
            WorldManager.clear_cache()
            return True
    # ==========================================
    # 1. OLUŞTURMA İŞLEMLERİ (CREATE)
    # ==========================================

    @staticmethod
    def create_character(
        name: str, race: str, char_class: str, alignment: str,
        faction_id: str = None, faction_role: str = "",
        is_player: bool = False, player_name: str = "", level: int = 1,
        hp_current: int = 10, hp_max: int = 10, armor_class: int = 10, speed: str = "30 ft",
        stats_json: str = None, spells_and_features: str = "",
        aliases: str = "", content_md: str = "", image_path: str = ""
    ):
        with get_db() as db:
            default_stats = '{"STR":10,"DEX":10,"CON":10,"INT":10,"WIS":10,"CHA":10}'
            char_stats = Character(
                race=race, char_class=char_class, alignment=alignment,
                faction_id=faction_id, faction_role=faction_role,
                is_player=is_player, player_name=player_name, level=level,
                hp_current=hp_current, hp_max=hp_max, armor_class=armor_class, speed=speed,
                stats_json=stats_json or default_stats,
                spells_and_features=spells_and_features
            )
            entity = Entity(
                name=name, aliases=aliases, entity_type="character",
                content_md=content_md, image_path=image_path, character=char_stats
            )
            db.add(entity)
            db.flush()
            _ = entity.character
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_item(name: str, item_type: str, rarity: str, value: str = "", specialS: str = "", owner_id:str=None, location_id:str=None, aliases: str = "", content_md: str = "", image_path: str = ""):
        with get_db() as db:
            item_stats = Item(item_type=item_type, rarity=rarity, value=value, specialS=specialS, owner_id=owner_id, location_id=location_id)
            entity = Entity(
                name=name, aliases=aliases, entity_type="item",
                content_md=content_md, image_path=image_path, item=item_stats
            )
            db.add(entity)
            db.flush()
            _ = entity.item
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_location(name: str, population: str, religion: str, climate: str, ruler: str, aliases: str = "", content_md: str = "", image_path: str = ""):
        with get_db() as db:
            location_info = Location(population=population, religion=religion, climate=climate, ruler=ruler)
            entity = Entity(
                name=name, aliases=aliases, entity_type="location",
                content_md=content_md, image_path=image_path, location=location_info
            )
            db.add(entity)
            db.flush()
            _ = entity.location
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_god(name: str, alignment: str, domain: str, symbol: str = "", aliases: str = "", content_md: str = "", image_path: str = ""):
        with get_db() as db:
            god_info = God(alignment=alignment, domain=domain, symbol=symbol)
            entity = Entity(
                name=name, aliases=aliases, entity_type="god",
                content_md=content_md, image_path=image_path, god=god_info
            )
            db.add(entity)
            db.flush()
            _ = entity.god
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_district(name: str, parent_location_id: str, district_type: str, ruler_or_owner: str = "", aliases: str = "", content_md: str = "", image_path: str = ""):
        with get_db() as db:
            district_info = District(
                parent_location_id=parent_location_id,
                district_type=district_type,
                ruler_or_owner=ruler_or_owner
            )
            entity = Entity(
                name=name, aliases=aliases, entity_type="district",
                content_md=content_md, image_path=image_path, district=district_info
            )
            db.add(entity)
            db.flush()

            # Şehir ile bu mekan arasına çift taraflı Wiki linki ekle
            if parent_location_id:
                db.add(EntityLink(source_id=parent_location_id, target_id=entity.id))
                db.add(EntityLink(source_id=entity.id, target_id=parent_location_id))

            _ = entity.district
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_faction(name:str, faction_type:str, leader:str="", headquarters:str="", motto:str="", alignment:str="", aliases:str="", content_md:str="", image_path:str=""):
        with get_db() as db:
            faction_info = Faction(faction_type=faction_type, leader=leader, headquarters=headquarters, motto=motto, alignment=alignment)
            entity = Entity(name=name, aliases=aliases, entity_type="faction",
                            content_md=content_md, image_path=image_path, faction=faction_info)
            db.add(entity)
            db.flush()
            _ = entity.faction
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_monster(
        name: str, cr: str = "1", monster_type: str = "İnsansı", size: str = "Orta",
        armor_class: int = 10, hp_max: int = 10, speed: str = "30 ft",
        stats_json: str = None, actions_json: str = None, traits: str = "",
        aliases: str = "", content_md: str = "", image_path: str = ""
    ):
        with get_db() as db:
            default_stats = '{"STR":10,"DEX":10,"CON":10,"INT":10,"WIS":10,"CHA":10}'
            monster_stats = Monster(
                cr=cr, monster_type=monster_type, size=size,
                armor_class=armor_class, hp_max=hp_max, speed=speed,
                stats_json=stats_json or default_stats,
                actions_json=actions_json or "[]",
                traits=traits
            )
            entity = Entity(
                name=name, aliases=aliases, entity_type="monster",
                content_md=content_md or f"# {name}\n\nCR {cr} seviyesinde bir {monster_type}.",
                image_path=image_path, monster=monster_stats
            )
            db.add(entity)
            db.flush()
            _ = entity.monster
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def create_lore(name: str, category: str = "Evren Bilgisi", era: str = "", aliases: str = "", content_md: str = "", image_path: str = ""):
        with get_db() as db:
            lore_stats = Lore(category=category, era=era)
            entity = Entity(
                name=name, aliases=aliases, entity_type="lore",
                content_md=content_md or f"# {name}\n\n{category}",
                image_path=image_path, lore=lore_stats
            )
            db.add(entity)
            db.flush()
            _ = entity.lore
            WorldManager.clear_cache()
            return entity

    # ==========================================
    # 2. OKUMA VE ARAMA İŞLEMLERİ (READ / SEARCH)
    # ==========================================

    @staticmethod
    def get_entity_summaries(include_secret: bool = True):
        """Sol menü, sayaçlar ve link haritası için hafif önbellekli liste döner."""
        rows = _cached_entity_summaries(get_active_universe())
        items = [SimpleNamespace(**r) for r in rows]
        if not include_secret:
            return [e for e in items if not e.is_secret]
        return items

    @staticmethod
    def get_summary_by_id(entity_id: str):
        """Önbellekli özet listeden ID ile hızlı varlık özeti döner."""
        if not entity_id:
            return None
        return next(
            (e for e in WorldManager.get_entity_summaries(include_secret=True) if e.id == entity_id),
            None,
        )

    @staticmethod
    def search_summaries(keyword: str, include_secret: bool = True):
        """Önbellekli özet listede isim ve takma ad araması yapar."""
        items = WorldManager.get_entity_summaries(include_secret=include_secret)
        if not keyword:
            return items
        kw = keyword.lower()
        return [e for e in items if kw in e.name.lower() or kw in e.aliases.lower()]

    @staticmethod
    def get_backlinks(entity_id: str):
        """Bir sayfaya bağlantı veren varlıkların özetlerini önbellekten döner."""
        rows = _cached_backlinks(get_active_universe(), entity_id)
        return [SimpleNamespace(**r) for r in rows]

    @staticmethod
    def get_all_entities(include_secret: bool = True):
        with get_db() as db:
            query =  db.query(Entity).options(*ENTITY_LOAD_OPTIONS)
            if not include_secret: 
                query = query.filter(Entity.is_secret.is_not(True))
            return query.all()

    @staticmethod
    def getEntityByName(name: str):
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).filter(Entity.name == name).first()

    @staticmethod
    def getEntityById(entity_id: str):
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).filter(Entity.id == entity_id).first()

    @staticmethod
    def getDistrictsOfLocation(location_id: str):
        """Bir şehre bağlı tüm alt mekanları (bar, pazar vb.) getirir."""
        with get_db() as db:
            return db.query(Entity).join(District, District.entity_id == Entity.id).filter(
                District.parent_location_id == location_id
            ).all()

    @staticmethod
    def get_faction_members(faction_id: str):
        """Bir loncaya bağlı tüm karakterleri getirir."""
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).join(Character, Character.entity_id == Entity.id).filter(Character.faction_id == faction_id).all()

    @staticmethod
    def get_character_inventory(character_id:str):
        """Bir karaktere ait tüm eşyaları getirir."""
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).join(Item, Item.entity_id == Entity.id).filter(Item.owner_id == character_id).all()

    @staticmethod
    def get_location_inventory(location_id:str):
        """Bir markette veya dükkanda bulunan eşyaları getirir."""
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).join(Item, Item.entity_id == Entity.id).filter(Item.location_id == location_id).all()    

    @staticmethod
    def bulk_add_faction_members(faction_id:str, roster:list[dict]):
        """Üretilen kadroyu topluca Character olarak veritabanına ekler."""
        with get_db() as db:
            created = []
            for member in roster:
                name = member.get("name", "").strip()
                role = member.get("role", "").strip()
                if not name:
                    continue
                char_stats = Character(race="Bilinmiyor", char_class="NPC", alignment="Tarafsız", faction_id=faction_id, faction_role=role)
                entity = Entity(name=name, entity_type="character", content_md=f"{name} bu loncanın bir üyesidir.", character=char_stats)
                db.add(entity)
                created.append(entity)
            db.flush()
            WorldManager.clear_cache()
            return created

    @staticmethod
    def update_character_hp(character_id: str, delta: int):
        """Karakterin canını delta kadar artırır/azaltır. (0 ile hp_max arasında sınırlar)."""
        with get_db() as db:
            char = db.query(Character).filter(Character.entity_id == character_id).first()
            if char:
                max_hp = char.hp_max or 10
                current = char.hp_current if char.hp_current is not None else max_hp
                char.hp_current = max(0, min(max_hp, current + delta))
                db.flush()
                WorldManager.clear_cache()
                return char.hp_current
            return None

    @staticmethod
    def get_modifier(score: int) -> str:
        """16 gibi bir stat skorundan '+3', 8 için '-1' modifikatör üretir."""
        mod = (score - 10) // 2
        return f"+{mod}" if mod >= 0 else str(mod)

    @staticmethod
    def get_characters_by_player_status(is_player: bool):
        """Sadece oyuncuları veya sadece NPC'leri getirir."""
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).join(Character, Character.entity_id == Entity.id).filter(
                Character.is_player == is_player
            ).all()

    @staticmethod
    def get_all_monsters():
        """Tüm canavarları döner."""
        with get_db() as db:
            return db.query(Entity).options(*ENTITY_LOAD_OPTIONS).filter(Entity.entity_type == "monster").all()

    @staticmethod
    def get_all_items():
        """Tüm eşyaları yalnızca Item tablosuyla birlikte hızlıca döner."""
        with get_db() as db:
            return db.query(Entity).options(joinedload(Entity.item)).filter(Entity.entity_type == "item").all()

    @staticmethod
    def import_srd_monster(monster_data: dict):
        """Hazır bir SRD canavarını veritabanına ekler (eğer yoksa)."""
        import json
        m_name = monster_data["name"]
        existing = WorldManager.getEntityByName(m_name)
        if existing:
            return existing

        stats_json = json.dumps(monster_data.get("stats", {}))
        actions_json = json.dumps(monster_data.get("actions", []))
        return WorldManager.create_monster(
            name=m_name,
            cr=monster_data.get("cr", "1"),
            monster_type=monster_data.get("monster_type", "Canavar"),
            size=monster_data.get("size", "Orta"),
            armor_class=monster_data.get("armor_class", 10),
            hp_max=monster_data.get("hp_max", 10),
            speed=monster_data.get("speed", "30 ft"),
            stats_json=stats_json,
            actions_json=actions_json,
            traits=monster_data.get("traits", ""),
            content_md=f"# {m_name}\n\n**CR {monster_data.get('cr', '1')}** — {monster_data.get('size', 'Orta')} {monster_data.get('monster_type', 'Canavar')}\n\n{monster_data.get('traits', '')}"
        )

    @staticmethod
    def search(keyword: str, include_secret: bool = True):
        with get_db() as db:
            pattern = f"%{keyword}%"
            query = db.query(Entity).options(*ENTITY_LOAD_OPTIONS).filter((Entity.name.ilike(pattern)) | (Entity.aliases.ilike(pattern)))
            if not include_secret:
                query = query.filter(Entity.is_secret.is_not(True))
            return query.all()

    # ==========================================
    # 3. GÜNCELLEME VE SİLME (UPDATE / DELETE)
    # ==========================================

    @staticmethod
    def updateEntity(entity_id: str, **fields):
        with get_db() as db:
            entity = db.query(Entity).filter(Entity.id == entity_id).first()
            if not entity:
                print("Güncellenecek varlık bulunamadı.")
                return None

            sub_models = [entity.character, entity.item, entity.location, entity.god, entity.district, entity.faction, entity.monster, entity.lore]

            for key, value in fields.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
                else:
                    updated_in_sub = False
                    for sub in sub_models:
                        if sub and hasattr(sub, key):
                            setattr(sub, key, value)
                            updated_in_sub = True
                            break
                    if not updated_in_sub:
                        print(f"Uyarı: '{key}' alanı bulunamadı, atlandı.")

            db.flush()
            db.refresh(entity)
            WorldManager.clear_cache()
            return entity

    @staticmethod
    def deleteEntity(entity_id: str) -> bool:
        with get_db() as db:
            entity = db.query(Entity).filter(Entity.id == entity_id).first()
            if not entity:
                return False

            # Bağlı tüm harita pinlerini ve wiki linklerini temizle
            db.query(EntityLink).filter(
                (EntityLink.source_id == entity_id) | (EntityLink.target_id == entity_id)
            ).delete()
            db.query(MapPin).filter(
                (MapPin.target_entity_id == entity_id) | (MapPin.location_id == entity_id)
            ).delete()
            db.query(TimelineEvent).filter(TimelineEvent.linked_entity_id == entity_id).update(
                {"linked_entity_id": None}
            )

            db.delete(entity)
            WorldManager.clear_cache()
            return True

    # ==========================================
    # 4. HARİTA PİNLERİ (MAP PINS)
    # ==========================================

    @staticmethod
    def add_map_pin(
        map_type: str,
        target_entity_id: str = None,
        x: float = 0.0,
        y: float = 0.0,
        location_id: str = None,
        label: str = "",
        pin_kind: str = "entity",
        note_text: str = "",
        image_path: str = "",
        is_secret: bool = False,
        auto_link: bool = True,
    ):
        """Harita üzerine kart veya serbest oda/tuzak/bulmaca notu pini ekler."""
        if auto_link and note_text:
            from linker import WikiLinker
            note_text = WikiLinker.autoLink(note_text)
        with get_db() as db:
            pin = MapPin(
                map_type=map_type,
                target_entity_id=target_entity_id,
                location_id=location_id,
                x=round(float(x), 2),
                y=round(float(y), 2),
                label=label,
                pin_kind=pin_kind or ("entity" if target_entity_id else "room"),
                note_text=note_text or "",
                image_path=image_path or "",
                is_secret=bool(is_secret),
            )
            db.add(pin)
            db.flush()
            db.refresh(pin)
            WorldManager.clear_cache()
            return pin

    @staticmethod
    def get_map_pins(map_type: str, location_id: str = None, include_secret: bool = True):
        raw_pins = _cached_map_pins(get_active_universe(), map_type, location_id, include_secret)
        return [(SimpleNamespace(**p), SimpleNamespace(**e) if e else None) for p, e in raw_pins]

    @staticmethod
    def update_map_pin(pin_id: str, auto_link: bool = True, **fields):
        """Mevcut bir harita pininin notunu, türünü veya gizliliğini günceller."""
        return WorldManager._update_record(MapPin, pin_id, link_fields=("note_text",), auto_link=auto_link, **fields)

    @staticmethod
    def delete_map_pin(pin_id: str):
        return WorldManager._delete_record(MapPin, pin_id)

    @staticmethod
    def get_encounter():
        return copy.deepcopy(_cached_encounter(get_active_universe()))

    @staticmethod
    def save_encounter(enc_dict:dict):
        with get_db() as db:
            row = db.query(EncounterState).filter(EncounterState.id == 1).first()
            if not row:
                row = EncounterState(id = 1)
                db.add(row)
            row.is_active = enc_dict.get("is_active", False)
            row.round_num = enc_dict.get("round", 1)
            row.turn_idx = enc_dict.get("turn_idx",0)
            row.last_roll = str(enc_dict.get("last_roll",""))
            row.combatants_json = json.dumps(enc_dict.get("combatants", []))
            db.flush()
            WorldManager.clear_cache()
            return row   

    # ==========================================
    # 5.  OTURUM GÜNLÜĞÜ (SESSIONS)
    # ==========================================

    @staticmethod
    def get_session(include_unpublished: bool = True):
        parts = _cached_session(get_active_universe(), include_unpublished)
        return [SimpleNamespace(**r) for r in parts]

    @staticmethod
    def get_next_session_number() -> int:
        sessions= WorldManager.get_session(include_unpublished=True)
        if not sessions:
            return 1
        return max(s.session_number for s in sessions) + 1

    @staticmethod
    def create_session(session_number:int, title:str, session_date:str="", summary_player:str="", dm_notes:str="", is_published:bool=False ,auto_link:bool=True):
        if auto_link:
            from linker import WikiLinker
            summary_player = WikiLinker.autoLink(summary_player or "")
            dm_notes = WikiLinker.autoLink(dm_notes or "")
        with get_db() as db:
            session = SessionLog(session_number=session_number,title=title,session_date=session_date,summary_player=summary_player,dm_notes=dm_notes,is_published=is_published)
            db.add(session)
            db.flush()
            db.refresh(session)
            WorldManager.clear_cache()
            return session

    @staticmethod
    def update_session(session_id:str, auto_link:bool=True, **fields):
        return WorldManager._update_record(
            SessionLog, session_id, link_fields=("summary_player", "dm_notes"), auto_link=auto_link, **fields
        )

    @staticmethod
    def delete_session(session_id:str) -> bool:
        return WorldManager._delete_record(SessionLog, session_id)

    # ==========================================
    # 5B. ZAMAN ÇİZELGESİ (TIMELINE EVENTS)
    # ==========================================

    @staticmethod
    def get_timeline_events(include_secret: bool = True) -> list[SimpleNamespace]:
        """Evren zaman çizelgesi olaylarını kronolojik sırada döner."""
        rows = _cached_timeline_events(get_active_universe(), include_secret)
        return [SimpleNamespace(**r) for r in rows]

    @staticmethod
    def create_timeline_event(
        title: str,
        date_label: str = "",
        sort_order: int = 0,
        era: str = "",
        teaser: str = "",
        description: str = "",
        dm_notes: str = "",
        linked_entity_id: str = None,
        is_secret: bool = False,
        auto_link: bool = True,
    ):
        """Zaman çizelgesine yeni bir tarihsel olay ekler."""
        if auto_link:
            from linker import WikiLinker
            description = WikiLinker.autoLink(description or "")
            dm_notes = WikiLinker.autoLink(dm_notes or "")
        with get_db() as db:
            ev = TimelineEvent(
                title=title,
                date_label=date_label or "",
                sort_order=int(sort_order or 0),
                era=era or "",
                teaser=teaser or "",
                description=description or "",
                dm_notes=dm_notes or "",
                linked_entity_id=linked_entity_id or None,
                is_secret=bool(is_secret),
            )
            db.add(ev)
            db.flush()
            db.refresh(ev)
            WorldManager.clear_cache()
            return ev

    @staticmethod
    def update_timeline_event(event_id: str, auto_link: bool = True, **fields):
        """Mevcut bir zaman çizelgesi olayını günceller."""
        return WorldManager._update_record(
            TimelineEvent, event_id, link_fields=("description", "dm_notes"), auto_link=auto_link, **fields
        )

    @staticmethod
    def delete_timeline_event(event_id: str) -> bool:
        """Zaman çizelgesi olayını kalıcı olarak siler."""
        return WorldManager._delete_record(TimelineEvent, event_id)

    # ==========================================
    # 6. KART İÇİ BİLGİ SİSİ
    # ==========================================

    @staticmethod
    def get_visibility_flags(entity) -> dict:
        flags = dict(DEFAULT_VISIBILITY_FLAGS)
        raw = getattr(entity, "player_visibility_json", "") or ""
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed,dict):
                    for k in flags:
                        if k in parsed:
                            flags[k]  = bool(parsed[k])
            except Exception:pass
        return flags

    @staticmethod
    def reveal_entity_to_players(entity_id:str, full:bool = False):
        flags = dict({k: bool(full) for k in DEFAULT_VISIBILITY_FLAGS})
        return WorldManager.updateEntity(entity_id,is_secret=False,player_visibility_json = json.dumps(flags))

    @staticmethod
    def bulk_set_visibility(only_non_pc:bool=True, visible:bool=True):
        target_json = json.dumps({k: bool(visible) for k in DEFAULT_VISIBILITY_FLAGS})
        with get_db() as db:
            query = db.query(Entity).options(*ENTITY_LOAD_OPTIONS).all()
            for e in query:
                if e.entity_type == "monster":
                    continue
                if (only_non_pc and e.character and getattr(e.character,"is_player",False)):
                    continue
                e.player_visibility_json = target_json
            db.flush()
            WorldManager.clear_cache()


    @staticmethod
    def analyze_session_mention(text:str) -> dict:
        from linker import WikiLinker
        linked_text = WikiLinker.autoLink(text or "")
        mentioned_names = {n.lower() for n in WikiLinker.extractLinks(linked_text)}
        secret_list = []
        locked_list = []
        summary_list = WorldManager.get_entity_summaries(include_secret=True)
        for e in summary_list:
            if (e.entity_type != "monster") and (e.name.lower() in mentioned_names):
                if e.is_secret: secret_list.append(e)
                elif not e.has_player_info: locked_list.append(e)
        return {"secret":secret_list, "locked_details": locked_list}

    # ==========================================
    # 7. MATERYAL KATALOĞU, MÜZİK, ZAR KAYDI
    # ==========================================

    @staticmethod
    def get_materials():
        rows = _cached_materials(get_active_universe())
        return [SimpleNamespace(**r) for r in rows]

    @staticmethod
    def create_material(name:str, category:str = "Genel", unit:str = "adet", description:str = ""):
        with get_db() as db:
            material = Material(name=name.strip(), category=category.strip() or "Genel", unit=unit.strip() or "adet",description=description.strip())
            db.add(material)
            db.flush()
            db.refresh(material)
            WorldManager.clear_cache()
            return material

    @staticmethod
    def delete_material(material_id:str) -> bool:
        with get_db() as db:
            material = db.query(Material).filter(Material.id == material_id).first()
            if not material:
                return False
            db.delete(material)
            WorldManager.clear_cache()
            return True

    @staticmethod
    def import_dnd_materials() -> tuple[int, int]:
        """Standart D&D 5e büyü materyallerini mükerrer kayıt oluşturmadan evrene aktarır."""
        from utils.dnd_materials import DND5E_SPELL_MATERIALS
        added = 0
        with get_db() as db:
            existing = {r[0].strip().lower() for r in db.query(Material.name).all() if r[0]}
            for name, category, unit, description in DND5E_SPELL_MATERIALS:
                if name.strip().lower() in existing:
                    continue
                db.add(Material(
                    name=name.strip(),
                    category=category.strip(),
                    unit=unit.strip(),
                    description=description.strip(),
                ))
                existing.add(name.strip().lower())
                added += 1
            db.flush()
            total = db.query(Material).count()
        WorldManager.clear_cache()
        return added, total

    @staticmethod
    def get_audio_state():
        row = _cached_audio_state(get_active_universe())
        return SimpleNamespace(**row)

    @staticmethod
    def save_audio_state(is_playing:bool, track_path:str= ""):
        with get_db() as db:
            row = db.query(AudioState).filter(AudioState.id == 1).first()
            if not row:
                row = AudioState(id=1)
                db.add(row)
            row.is_playing = is_playing
            row.track_path = track_path
            row.updated_at = str(time.time())
            db.flush()
            db.refresh(row)
            WorldManager.clear_cache()
            return row

    @staticmethod
    def set_last_global_roll(roller:str, dice_expr:str, rolls: list[int], total:int, is_nat20:bool=False, is_nat1:bool=False):
        store = _get_roll_store()
        with store["lock"]:
            store["roll"] = {"id":f"{time.time():.6f}", "roller":roller, "dice_expr":dice_expr, 
                             "rolls":list(rolls), "total":total, "is_nat20":is_nat20, "is_nat1":is_nat1}
        return store

    @staticmethod
    def get_last_global_roll():
        store = _get_roll_store()
        with store["lock"]:
            if store["roll"]:
                return dict(store["roll"])
            return None

    @staticmethod
    def _parse_pouch_json(raw: str) -> list[dict]:
        """Karakter kesesi JSON metnini geçerli {material_id, qty} listesine dönüştürür."""
        if not raw:
            return []
        try:
            parsed = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            return []
        if not isinstance(parsed, list):
            return []

        result = []
        for entry in parsed:
            if not isinstance(entry, dict):
                continue
            mat_id = entry.get("material_id")
            if not mat_id:
                continue
            try:
                qty = int(entry.get("qty", 0))
            except (ValueError, TypeError):
                continue
            if qty > 0:
                result.append({"material_id": mat_id, "qty": qty})
        return result

    @staticmethod
    def get_character_pouch(character_id: str):
        """Karakterin kesesindeki materyalleri DM kataloğuyla eşleştirerek döner."""
        with get_db() as db:
            char = db.query(Character).filter(Character.entity_id == character_id).first()
            if not char:
                return []
            raw_items = WorldManager._parse_pouch_json(char.pouch_json)
        if not raw_items:
            return []

        catalog = {m.id: m for m in WorldManager.get_materials()}
        pouch_items = []
        for item in raw_items:
            mat = catalog.get(item["material_id"])
            if not mat:
                continue
            pouch_items.append(SimpleNamespace(
                material_id=mat.id,
                name=mat.name,
                category=mat.category,
                unit=mat.unit,
                description=mat.description,
                qty=item["qty"],
            ))
        return sorted(pouch_items, key=lambda x: (x.category.lower(), x.name.lower()))

    @staticmethod
    def add_or_update_pouch_item(character_id: str, material_id: str, qty: int) -> bool:
        """Karakter kesesindeki materyal adetini ayarlar; 0 veya altına düşerse keseden çıkarır."""
        if not material_id:
            return False
        qty = int(qty)
        with get_db() as db:
            if qty > 0:
                material = db.query(Material).filter(Material.id == material_id).first()
                if not material:
                    return False
            char = db.query(Character).filter(Character.entity_id == character_id).first()
            if not char:
                return False

            items = [
                entry for entry in WorldManager._parse_pouch_json(char.pouch_json)
                if entry["material_id"] != material_id
            ]
            if qty > 0:
                items.append({"material_id": material_id, "qty": qty})
            char.pouch_json = json.dumps(items, ensure_ascii=False)
            db.flush()
        WorldManager.clear_cache()
        return True

    @staticmethod
    def adjust_pouch_qty(character_id: str, material_id: str, delta: int) -> bool:
        """Karakter kesesindeki materyal adetini delta kadar artırır veya azaltır."""
        current_qty = next(
            (p.qty for p in WorldManager.get_character_pouch(character_id) if p.material_id == material_id),
            0,
        )
        new_qty = current_qty + int(delta)
        if current_qty == 0 and new_qty <= 0:
            return False
        return WorldManager.add_or_update_pouch_item(character_id, material_id, new_qty)

    @staticmethod
    def get_graph_data(include_secret: bool = False, theme_mode: str = "parchment") -> dict:
        """Aktif evren için tema ve Fog-of-War filtreli interaktif ağ (düğüm ve bağ) verisini döner."""
        from utils.theme import DEFAULT_META, TYPE_META

        raw = _cached_graph_data(get_active_universe())
        session_meta = {
            "label": "Oturum",
            "accent": "#C26D18",
            "dark_accent": "#F59E0B",
        }

        visible_nodes_map = {}
        nodes = []
        for n in raw.get("nodes", []):
            if n["type_key"] == "monster":
                continue
            if (not include_secret) and n["is_secret"]:
                continue
            tk = n["type_key"]
            meta = session_meta if tk == "session" else TYPE_META.get(tk, DEFAULT_META)
            # Buğulu koyu Evren Atlası tuvalinde her tema modunda okunaklı parlak düğüm tonları kullanılır.
            color = meta.get("dark_accent", meta["accent"])
            node_out = {
                "id": n["id"],
                "kind": n["kind"],
                "name": n["name"],
                "type_key": tk,
                "type_label": meta.get("label", "Kayıt"),
                "color": color,
                "is_secret": bool(n["is_secret"]),
                "is_locked": bool(n["is_locked"]),
                "nav_target": n["nav_target"],
                "sid": n["sid"],
                "subtitle": n["dm_subtitle"] if include_secret else n["player_subtitle"],
                "excerpt": n["dm_excerpt"] if include_secret else n["player_excerpt"],
                "degree": 0,
            }
            visible_nodes_map[node_out["id"]] = node_out
            nodes.append(node_out)

        # Paralel / çift yönlü bağları tek temiz kenarda birleştir (öncelik: relation > session > link)
        kind_rank = {"relation": 3, "session": 2, "link": 1}
        merged_edges: dict[tuple[str, str], dict] = {}
        for ed in raw.get("edges", []):
            src, tgt = ed["source"], ed["target"]
            if src == tgt or src not in visible_nodes_map or tgt not in visible_nodes_map:
                continue
            if (not include_secret) and (not ed.get("player_safe", False)):
                continue
            pair = (src, tgt) if src < tgt else (tgt, src)
            cur = merged_edges.get(pair)
            if cur is None:
                merged_edges[pair] = {
                    "source": pair[0],
                    "target": pair[1],
                    "kind": ed["kind"],
                    "label": ed.get("label", ""),
                }
            else:
                new_r = kind_rank.get(ed["kind"], 0)
                cur_r = kind_rank.get(cur["kind"], 0)
                if new_r > cur_r or (new_r == cur_r and not cur["label"] and ed.get("label")):
                    cur["kind"] = ed["kind"]
                    cur["label"] = ed.get("label", "")

        edges = list(merged_edges.values())
        for ed in edges:
            visible_nodes_map[ed["source"]]["degree"] += 1
            visible_nodes_map[ed["target"]]["degree"] += 1

        return {"nodes": nodes, "edges": edges}

    @staticmethod
    def remove_pouch_item(character_id: str, material_id: str) -> bool:
        """Materyali karakter kesesinden tamamen kaldırır."""
        return WorldManager.add_or_update_pouch_item(character_id, material_id, 0)

