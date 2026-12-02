import os
import streamlit as st
import streamlit.components.v1 as components
from utils.constants import BASE_DIR, TYPE_ICONS, goTo
from utils.media import imageToDataUri

# Özel HTML/JS harita bileşeni
_mapComponent = components.declare_component(
    "interactive_map",
    path=os.path.join(BASE_DIR, "components", "interactive_map"),
)


PIN_KIND_META = {
    "entity": {"icon": "📍", "label": "Varlık Kartı"},
    "room": {"icon": "🚪", "label": "Oda / Alan"},
    "trap": {"icon": "⚠️", "label": "Tuzak / Tehlike"},
    "puzzle": {"icon": "🧩", "label": "Bulmaca / Mekanizma"},
    "loot": {"icon": "💰", "label": "Hazine / İpucu"},
}


def get_pin_display(pin, entity=None) -> tuple[str, str, str]:
    """Pin türüne göre (ikon, görünen etiket, tür adı) üçlüsünü döner."""
    kind = getattr(pin, "pin_kind", "entity") or "entity"
    meta = PIN_KIND_META.get(kind, PIN_KIND_META["entity"])
    if entity:
        icon = TYPE_ICONS.get(entity.entity_type, "📍")
        label = getattr(pin, "label", "") or entity.name
        return icon, label, entity.name
    label = getattr(pin, "label", "") or meta["label"]
    return meta["icon"], label, meta["label"]


def interactiveMap(image_path: str, pins_data: list, key: str, selected_pin_id: str | None = None):
    """
    Harita görselini ve pinlerini çizer.
    - Varlık kartına bağlı pine tıklanırsa ilgili wiki sayfasına gider.
    - Serbest not pinine tıklanırsa seçili pin ID'sini session_state içine kaydeder.
    - Haritaya tıklanırsa koordinatları (x, y) session_state içine kaydeder.
    """
    pendingKey = f"{key}_pending"
    selectedKey = f"{key}_selected_pin"
    lastKey = f"{key}_last_ts"

    pins = []
    for p, e in pins_data:
        icon, label, _ = get_pin_display(p, e)
        is_sec = bool(getattr(p, "is_secret", False) or (getattr(e, "is_secret", False) if e else False))
        pins.append(
            {
                "id": getattr(p, "id", ""),
                "x": p.x,
                "y": p.y,
                "label": label,
                "name": e.name if e else "",
                "icon": icon,
                "is_secret": is_sec,
            }
        )
    preview = st.session_state.get(pendingKey)

    result = _mapComponent(
        img=imageToDataUri(image_path, os.path.getmtime(image_path)),
        pins=pins,
        preview=list(preview) if preview else None,
        selected_pin_id=selected_pin_id,
        key=key,
        default=None,
    )

    # Aynı tıklamayı birden fazla kez işlemeyi önleme
    if not result or result.get("ts") == st.session_state.get(lastKey):
        return
    st.session_state[lastKey] = result["ts"]

    action = result.get("action")
    if action == "goto":
        st.session_state.pop(pendingKey, None)
        st.session_state.pop(selectedKey, None)
        goTo(result["name"])
        st.rerun()
    elif action == "select_pin":
        st.session_state.pop(pendingKey, None)
        st.session_state[selectedKey] = result.get("pin_id")
        st.rerun()
    elif action == "click":
        st.session_state.pop(selectedKey, None)
        st.session_state[pendingKey] = (result["x"], result["y"])
        st.rerun()
