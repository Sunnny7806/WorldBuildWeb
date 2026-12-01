import atexit
import os
import re
import shutil
import socket
import subprocess
import threading
import time
from urllib.parse import quote
import streamlit as st
from utils.constants import BASE_DIR

# DM'in yerel Wi-Fi/VPN IP linki ve opsiyonel Cloudflare geçici tünel bağlantısını yönetir.

_TRYCLOUDFLARE_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.IGNORECASE)


@st.cache_resource
def _get_tunnel_store() -> dict:
    return {"lock": threading.Lock(), "proc": None, "url": "", "error": ""}


def get_local_ips() -> list[str]:
    """Makinenin yerel ağ ve varsa VPN (Tailscale/Radmin vb.) IPv4 adreslerini listeler."""
    ips: list[str] = []

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            primary = sock.getsockname()[0]
            if primary and not primary.startswith("127."):
                ips.append(primary)
    except OSError:
        pass

    try:
        _, _, addr_list = socket.gethostbyname_ex(socket.gethostname())
        for ip in addr_list:
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass

    return ips or ["127.0.0.1"]


def build_invite_url(host: str, port: int = 8501, universe_name: str = "") -> str:
    """Oyuncuların doğrudan aktif evrene gireceği davet adresini üretir."""
    base = host if host.startswith(("http://", "https://")) else f"http://{host}:{port}"
    if universe_name:
        return f"{base}/?u={quote(universe_name)}"
    return base


def find_cloudflared() -> str | None:
    """Sistem PATH'inde veya proje kökünde cloudflared çalıştırılabilir dosyasını arar."""
    found = shutil.which("cloudflared")
    if found:
        return found
    local_exe = os.path.join(BASE_DIR, "cloudflared.exe")
    if os.path.isfile(local_exe):
        return local_exe
    return None


def _drain_tunnel_output(proc: subprocess.Popen, store: dict):
    """cloudflared çıktısından tünel URL'ini yakalar ve borunun dolmasını önler."""
    try:
        if not proc.stdout:
            return
        for line in proc.stdout:
            match = _TRYCLOUDFLARE_RE.search(line)
            if match:
                with store["lock"]:
                    if store["proc"] is proc:
                        store["url"] = match.group(0)
                        store["error"] = ""
    except Exception:
        pass


def stop_cloudflare_tunnel():
    """Açık geçici tünel sürecini güvenle sonlandırır."""
    store = _get_tunnel_store()
    with store["lock"]:
        proc = store.get("proc")
        store["proc"] = None
        store["url"] = ""
        store["error"] = ""
    if proc is not None and proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


atexit.register(stop_cloudflare_tunnel)


def start_cloudflare_tunnel(port: int = 8501) -> tuple[bool, str]:
    """cloudflared ile arka planda geçici HTTPS tüneli başlatır."""
    exe = find_cloudflared()
    if not exe:
        return False, "Sistemde `cloudflared` bulunamadı."

    store = _get_tunnel_store()
    with store["lock"]:
        existing = store.get("proc")
        if existing is not None and existing.poll() is None and store.get("url"):
            return True, store["url"]

    stop_cloudflare_tunnel()

    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        proc = subprocess.Popen(
            [exe, "tunnel", "--url", f"http://localhost:{port}", "--no-autoupdate"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=flags,
        )
    except OSError as exc:
        with store["lock"]:
            store["error"] = str(exc)
        return False, f"Tünel başlatılamadı: {exc}"

    with store["lock"]:
        store["proc"] = proc
        store["url"] = ""
        store["error"] = ""

    reader = threading.Thread(target=_drain_tunnel_output, args=(proc, store), daemon=True)
    reader.start()

    deadline = time.time() + 10.0
    while time.time() < deadline:
        with store["lock"]:
            if store["url"]:
                return True, store["url"]
        if proc.poll() is not None:
            break
        time.sleep(0.15)

    if proc.poll() is not None:
        stop_cloudflare_tunnel()
        return False, "Tünel beklenmedik şekilde kapandı (internet bağlantınızı kontrol edin)."

    return False, "Tünel adresi zamanında alınamadı; birkaç saniye sonra yenileyebilirsiniz."


def get_tunnel_status() -> dict:
    """Aktif tünel durumunu ve kurulum bilgisini döner."""
    available = bool(find_cloudflared())
    store = _get_tunnel_store()
    with store["lock"]:
        proc = store.get("proc")
        running = proc is not None and proc.poll() is None
        if not running and proc is not None:
            store["proc"] = None
            store["url"] = ""
        return {
            "available": available,
            "running": running,
            "url": store.get("url", "") if running else "",
            "error": store.get("error", ""),
        }
