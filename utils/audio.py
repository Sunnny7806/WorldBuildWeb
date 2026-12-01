import os
from utils.constants import BASE_DIR

# Çevrimdışı audio/ klasör yapısını tarayan ve güvenli dosya yolları sağlayan ses yardımcıları.

AUDIO_DIR = os.path.join(BASE_DIR, "audio")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
DEFAULT_CATEGORIES = ("Taverna", "Savas", "Zindan", "Gizem")
SUPPORTED_AUDIO_EXTS = (".mp3", ".wav", ".ogg", ".m4a")


def _is_supported_audio(filename: str) -> bool:
    """Dosya uzantısının desteklenen ses formatlarından biri olup olmadığını kontrol eder."""
    return filename.lower().endswith(SUPPORTED_AUDIO_EXTS)


def ensure_audio_dirs():
    """audio/, audio/sfx/ ve varsayılan kategori klasörlerini yoksa oluşturur."""
    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(SFX_DIR, exist_ok=True)
    for category in DEFAULT_CATEGORIES:
        os.makedirs(os.path.join(AUDIO_DIR, category), exist_ok=True)


def list_audio_tracks() -> dict[str, list[dict]]:
    """audio/ altındaki kategori klasörlerini tarar ve şarkı listesini sözlük olarak döner."""
    ensure_audio_dirs()
    catalog: dict[str, list[dict]] = {}

    for entry in sorted(os.listdir(AUDIO_DIR), key=str.lower):
        cat_path = os.path.join(AUDIO_DIR, entry)
        if not os.path.isdir(cat_path) or entry.lower() == "sfx" or entry.startswith("."):
            continue

        tracks = []
        for fn in sorted(os.listdir(cat_path), key=str.lower):
            full_path = os.path.join(cat_path, fn)
            if os.path.isfile(full_path) and _is_supported_audio(fn):
                tracks.append({
                    "name": os.path.splitext(fn)[0],
                    "rel_path": f"{entry}/{fn}",
                    "abs_path": full_path,
                })
        catalog[entry] = tracks

    return catalog


def resolve_track_path(rel_path: str) -> str | None:
    """Veritabanındaki göreli parça yolunu audio/ sınırları içinde doğrular."""
    if not rel_path:
        return None
    base_abs = os.path.abspath(AUDIO_DIR)
    target_abs = os.path.abspath(os.path.join(base_abs, rel_path))
    try:
        inside = os.path.commonpath([base_abs, target_abs]) == base_abs and target_abs != base_abs
    except ValueError:
        return None
    if inside and os.path.isfile(target_abs) and _is_supported_audio(target_abs):
        return target_abs
    return None


def find_sfx_file(sfx_name: str) -> str | None:
    """audio/sfx/ içinde istenen ada (ör. nat20, nat1) sahip ses dosyasını bulur."""
    if not sfx_name:
        return None
    ensure_audio_dirs()
    target_stem = sfx_name.strip().lower()
    for fn in sorted(os.listdir(SFX_DIR), key=str.lower):
        full_path = os.path.join(SFX_DIR, fn)
        stem, _ = os.path.splitext(fn)
        if os.path.isfile(full_path) and stem.lower() == target_stem and _is_supported_audio(fn):
            return full_path
    return None
