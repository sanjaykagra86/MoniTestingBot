"""
bgutil PO Token provider bootstrap (Aug 2026).

Why this file exists
--------------------
On datacenter IPs (Koyeb / Render / Heroku / Fly / any VPS) YouTube silently
"downgrades" the player response, so yt-dlp sees ZERO adaptive formats and
dies with:
    ERROR: Requested format is not available
and, when cookies are not used:
    ERROR: Sign in to confirm you're not a bot

The only reliable fix is a GVS **PO Token**. This module makes sure the
bgutil POT HTTP provider (http://127.0.0.1:4416) is running, starting it
locally if needed, and exposes its base URL to the yt-dlp command builder.
"""

import os
import shutil
import socket
import subprocess
import time
import urllib.request

DEFAULT_PORT = int(os.environ.get("POT_PORT", "4416"))
DEFAULT_URL = f"http://127.0.0.1:{DEFAULT_PORT}"

_SERVER_CANDIDATES = (
    "/opt/bgutil/server",                       # baked into the Docker image
    os.path.abspath("bgutil-pot/server"),
    os.path.expanduser("~/bgutil-ytdlp-pot-provider/server"),
)

_proc = None


def _ping(url: str, timeout: float = 3.0) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/ping", timeout=timeout) as r:
            return r.status == 200
    except Exception:
        return False


def _port_busy(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _server_dir() -> str:
    for d in _SERVER_CANDIDATES:
        if os.path.isfile(os.path.join(d, "build", "main.js")):
            return d
    return ""


def _clone_and_build() -> str:
    """Last-resort runtime build (only used if the image did not bake it in)."""
    if not (shutil.which("git") and shutil.which("node") and shutil.which("npm")):
        return ""
    target = os.path.abspath("bgutil-pot")
    try:
        if not os.path.isdir(target):
            subprocess.run(
                ["git", "clone", "--depth", "1",
                 "https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git", target],
                check=True, timeout=300,
            )
        srv = os.path.join(target, "server")
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"],
                       cwd=srv, check=True, timeout=900)
        subprocess.run(["npx", "tsc"], cwd=srv, check=True, timeout=600)
        return srv if os.path.isfile(os.path.join(srv, "build", "main.js")) else ""
    except Exception as e:
        print(f"[POT] runtime build failed: {e}")
        return ""


def ensure_pot_provider() -> str:
    """
    Return the base URL of a working bgutil POT provider, or '' if none.
    Safe to call many times.
    """
    global _proc

    external = os.environ.get("POT_PROVIDER_URL", "").strip().rstrip("/")
    if external:
        if _ping(external):
            print(f"[POT] using external provider {external}")
            return external
        print(f"[POT] external provider {external} not reachable, falling back to local")

    if _ping(DEFAULT_URL):
        return DEFAULT_URL

    if _proc is not None and _proc.poll() is None:
        return DEFAULT_URL if _ping(DEFAULT_URL) else ""

    if _port_busy(DEFAULT_PORT):
        return DEFAULT_URL if _ping(DEFAULT_URL) else ""

    if not shutil.which("node"):
        print("[POT] node not installed - PO tokens unavailable")
        return ""

    srv = _server_dir() or _clone_and_build()
    if not srv:
        print("[POT] bgutil provider server not found - PO tokens unavailable")
        return ""

    try:
        _proc = subprocess.Popen(
            ["node", "build/main.js", "--port", str(DEFAULT_PORT)],
            cwd=srv,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as e:
        print(f"[POT] could not start provider: {e}")
        return ""

    for _ in range(40):
        if _ping(DEFAULT_URL, timeout=1.5):
            print(f"[POT] provider ready on {DEFAULT_URL}")
            return DEFAULT_URL
        time.sleep(1)

    print("[POT] provider did not become ready in time")
    return ""
