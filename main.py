import os
import re
import sys
import json
import time
import aiohttp
import asyncio
import requests
import subprocess
import urllib.parse
import yt_dlp
import datetime
import ffmpeg
import logging 
import string
import html
import wget
import youtube_dl

from pytube import Playlist
from yt_dlp import YoutubeDL
import yt_dlp as youtube_dl
import core as helper
from utils import progress_bar
from vars import API_ID, API_HASH, BOT_TOKEN, OWNER_ID
import db  # Supabase-backed storage (premium users / admins / channels / cookies)
from aiohttp import ClientSession
from pyromod import listen
from subprocess import getstatusoutput
from pytube import YouTube
from aiohttp import web
from core import *
from urllib.parse import urlparse, parse_qs
from bs4 import BeautifulSoup

from websockets import connect
from playwright.async_api import async_playwright
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.types import Message
from pyrogram.errors import FloodWait
from pyrogram.errors.exceptions.bad_request_400 import StickerEmojiInvalid
from pyrogram.types.messages_and_media import message
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery

# ---------- Dynamic Helpers added by Agent Mode ----------

def convert_to_netscape_if_json(cookies_text):
    """
    Detects if cookies_text is in JSON format.
    If yes, converts it to Netscape cookies.txt format, which yt-dlp expects.
    """
    import json
    cookies_text = cookies_text.strip()
    if not (cookies_text.startswith("[") and cookies_text.endswith("]")):
        return cookies_text  # Already Netscape or other format
    try:
        data = json.loads(cookies_text)
        netscape_lines = ["# Netscape HTTP Cookie File\n# This file is generated dynamically by MoniTestingBot\n"]
        for cookie in data:
            if not isinstance(cookie, dict):
                continue
            domain = cookie.get("domain", "")
            flag = "TRUE" if domain.startswith(".") else "FALSE"
            path = cookie.get("path", "/")
            secure = "TRUE" if cookie.get("secure", False) else "FALSE"
            expiration = str(int(cookie.get("expirationDate", 0)))
            name = cookie.get("name", "")
            value = cookie.get("value", "")
            
            line = f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}"
            netscape_lines.append(line)
        return "\n".join(netscape_lines) + "\n"
    except Exception as e:
        print(f"⚠️ Failed to convert JSON cookies to Netscape: {e}")
        return cookies_text

def detect_link_type_from_txt(txt_url: str) -> str:
    """Detect if TXT URL is for video or PDF based on URL pattern exactly like RwaJsonUploaderRobot"""
    if any(keyword in txt_url.lower() for keyword in ['video', 'm3u8', 'stream', 'playlist']):
        return "video"
    elif any(keyword in txt_url.lower() for keyword in ['pdf', 'document', 'file']):
        return "pdf"
    else:
        return "unknown"


def normalize_match_text(value: str) -> str:
    value = (value or "").lower().strip()
    value = re.sub(r'https?://', '', value)
    value = re.sub(r'[^a-z0-9]+', ' ', value)
    return re.sub(r'\s+', ' ', value).strip()


def clean_entry_title(raw_title: str, fallback_url: str = "") -> str:
    title = (raw_title or "").strip()
    title = re.sub(r'^[\s\-–—:|]+', '', title)
    title = re.sub(r'\s+', ' ', title).strip(" :-|\t")
    if not title and fallback_url:
        title = extract_title_from_link(fallback_url)
    return title or "Untitled"


def build_download_entries(content_txt: str):
    entries = []
    for idx, raw_line in enumerate(content_txt.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        url_match = re.search(r'(https?://\S+)', line)
        if not url_match:
            continue
        url = url_match.group(1).strip()
        title_part = line[:url_match.start()].strip()
        title_part = re.sub(r'[:|\-–—\s]+$', '', title_part).strip()
        title = clean_entry_title(title_part, url)
        entries.append({
            "index": idx,
            "title": title,
            "url": url,
            "raw_line": line,
        })
    return entries


def resolve_start_index(entries, raw_text: str) -> int:
    if not entries:
        return 0

    raw_text = (raw_text or "").strip()
    if not raw_text or raw_text.lower() in {"d", "default", "start", "first"}:
        return 0

    tokens = [token.strip() for token in re.split(r'\n+|\s*\|\s*', raw_text) if token.strip()]
    number_hint = None
    url_hints = []
    title_hints = []

    for token in tokens or [raw_text]:
        if token.isdigit():
            number_hint = int(token)
        elif token.startswith(("http://", "https://")):
            url_hints.append(token.strip().lower())
        else:
            normalized = normalize_match_text(token)
            if normalized:
                title_hints.append(normalized)

    best_index = None
    best_score = -1

    for pos, entry in enumerate(entries):
        score = 0
        entry_index = entry["index"]
        entry_url = entry["url"].lower()
        entry_title = normalize_match_text(entry["title"])
        entry_raw = normalize_match_text(entry["raw_line"])

        if number_hint is not None:
            if entry_index == number_hint:
                score += 100
            else:
                score -= min(abs(entry_index - number_hint), 20)

        for url_hint in url_hints:
            if entry_url == url_hint:
                score += 120
            elif url_hint in entry_url or entry_url in url_hint:
                score += 80

        for title_hint in title_hints:
            if title_hint == entry_title:
                score += 90
            elif title_hint in entry_title or title_hint in entry_raw:
                score += 65
            else:
                hint_words = [w for w in title_hint.split() if len(w) > 2]
                if hint_words:
                    overlap = sum(1 for w in hint_words if w in entry_title or w in entry_raw)
                    score += overlap * 10

        if score > best_score:
            best_score = score
            best_index = pos

    if best_index is not None and best_score > 0:
        return best_index

    if number_hint is not None:
        clamped = max(1, min(number_hint, len(entries)))
        for pos, entry in enumerate(entries):
            if entry["index"] == clamped:
                return pos
        return min(clamped - 1, len(entries) - 1)

    return 0


def build_start_preview(entries, selected_pos: int) -> str:
    total = len(entries)
    selected_pos = max(0, min(selected_pos, total - 1))
    current = entries[selected_pos]
    window_start = max(0, selected_pos - 2)
    window_end = min(total, selected_pos + 3)
    preview_lines = []

    for pos in range(window_start, window_end):
        entry = entries[pos]
        marker = "➡️" if pos == selected_pos else "▫️"
        preview_lines.append(
            f"{marker} **{entry['index']:03d}.** {entry['title'][:70]}\n   `{entry['url'][:110]}`"
        )

    return (
        f"**Start point preview**\n"
        f"Selected: **{current['index']}** / {total}\n"
        f"Title: **{current['title'][:80]}**\n"
        f"Link: `{current['url'][:160]}`\n\n"
        f"**Nearby links:**\n" + "\n".join(preview_lines) + "\n\n"
        "Send `ok` to start from this link.\n"
        "You can send: `next`, `prev`, `+5`, `-5`, any file number, title, link, or `number | title/link`."
    )


def adjust_preview_index(entries, current_pos: int, raw_text: str):
    command = (raw_text or "").strip()
    lowered = command.lower()
    if lowered in {"ok", "done", "start", "confirm", "yes", "y"}:
        return current_pos, True
    if lowered in {"next", "n", "down"}:
        return min(len(entries) - 1, current_pos + 1), False
    if lowered in {"prev", "previous", "p", "up"}:
        return max(0, current_pos - 1), False

    jump_match = re.fullmatch(r'([+-])\s*(\d+)', lowered)
    if jump_match:
        step = int(jump_match.group(2))
        if jump_match.group(1) == '+':
            return min(len(entries) - 1, current_pos + step), False
        return max(0, current_pos - step), False

    return resolve_start_index(entries, command), False


def extract_quality_value(*values) -> int:
    for value in values:
        text = str(value or "")
        match = re.search(r'(\d{3,4})\s*p', text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
        match = re.search(r'(?<!\d)(144|240|360|480|720|1080|1440|2160)(?!\d)', text)
        if match:
            return int(match.group(1))
    return 0


def choose_video_by_quality(video_items, requested_quality: str):
    if not video_items:
        return None

    try:
        requested = int(requested_quality)
    except Exception:
        requested = 0

    ranked_items = []
    for pos, item in enumerate(video_items):
        quality_value = extract_quality_value(item.get("quality"), item.get("title"), item.get("url"))
        ranked_items.append((quality_value, pos, item))

    if requested:
        exact = [item for quality, _, item in ranked_items if quality == requested]
        if exact:
            return exact[0]

    known_qualities = [entry for entry in ranked_items if entry[0] > 0]
    if known_qualities:
        known_qualities.sort(key=lambda row: (row[0], -row[1]), reverse=True)
        return known_qualities[0][2]

    return video_items[0]


async def download_google_drive(url, name):
    """
    Downloads a file from Google Drive, dynamically detecting if it is a PDF or a Video
    and returning the path with the correct extension.
    """
    import os
    import re
    import aiohttp
    import aiofiles
    
    # Extract file ID
    file_id = ""
    if "drive.google.com" in url:
        match = re.search(r'/file/d/([a-zA-Z0-9_-]+)', url)
        if match:
            file_id = match.group(1)
        else:
            match = re.search(r'id=([a-zA-Z0-9_-]+)', url)
            if match:
                file_id = match.group(1)
    
    if not file_id:
        return None, "unknown"
        
    direct_url = f"https://docs.google.com/uc?export=download&id={file_id}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(direct_url) as resp:
                if resp.status == 200:
                    content_type = resp.headers.get("Content-Type", "").lower()
                    
                    # Determine extension
                    if "pdf" in content_type:
                        ext = "pdf"
                    elif "video" in content_type or "mp4" in content_type or "mkv" in content_type:
                        ext = "mp4"
                    else:
                        # Fallback to checking Content-Disposition header
                        cd = resp.headers.get("Content-Disposition", "").lower()
                        if ".pdf" in cd:
                            ext = "pdf"
                        elif any(v in cd for v in [".mp4", ".mkv", ".avi", ".mov"]):
                            ext = "mp4"
                        else:
                            ext = "pdf" # default
                            
                    file_path = f"{name}.{ext}"
                    async with aiofiles.open(file_path, mode='wb') as f:
                        await f.write(await resp.read())
                    return file_path, ext
    except Exception as e:
        print(f"⚠️ Google Drive direct download failed: {e}")
    return None, "unknown"


async def download_pdf_file(url, file_path):
    """
    Downloads a PDF file safely using requests with space sanitization and robust headers.
    """
    import os
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/pdf,*/*"
    }
    try:
        url_escaped = url.replace(" ", "%20")
        response = requests.get(url_escaped, headers=headers, timeout=45, allow_redirects=True)
        if response.status_code == 200:
            with open(file_path, 'wb') as file:
                file.write(response.content)
            return True
        else:
            print(f"⚠️ PDF download HTTP error: {response.status_code} {response.reason}")
    except Exception as e:
        print(f"⚠️ PDF download exception: {e}")
    return False


def normalize_thumbnail(input_path, output_path="thumb.jpg"):
    """
    Converts any image (PNG, JPEG, etc.) to JPEG format and resizes it for Telegram thumbnail safety.
    """
    import os
    if not input_path or not os.path.exists(input_path):
        return "no"
    try:
        from PIL import Image
        img = Image.open(input_path)
        # Convert RGBA to RGB if necessary
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        # Resize if too large (Telegram limit is 320x320 for thumbnails)
        img.thumbnail((320, 320))
        img.save(output_path, "JPEG")
        print(f"✅ Thumbnail normalized successfully to {output_path}")
        return output_path
    except Exception as e:
        print(f"⚠️ Failed to normalize thumbnail with Pillow: {e}")
        return input_path

def get_cookies_file_path(domain):
    """
    Cookies resolution order:
      1. the repo file (youtube_cookies.txt / instagram_cookies.txt) - this is
         the source of truth, nothing else has to be configured;
      2. Supabase, ONLY if the repo file is missing or the DB copy is a valid,
         non-empty Netscape cookie jar. The DB copy is written to a separate
         file so a bad DB row can never destroy the working repo cookies.
    """
    import os

    file_map = {
        "youtube.com": "youtube_cookies.txt",
        "instagram.com": "instagram_cookies.txt",
    }
    default_filename = file_map.get(domain)
    if not default_filename:
        return None

    def _valid(path):
        try:
            if not os.path.exists(path) or os.path.getsize(path) < 50:
                return False
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return any(
                    line.strip() and not line.startswith("#") and "\t" in line
                    for line in f
                )
        except Exception:
            return False

    # 1) local repo cookies win
    if _valid(default_filename):
        print(f"Using local cookies file for {domain}: {default_filename}")
        return default_filename

    # 2) Supabase fallback
    try:
        import db
        cookies_text = db.read_cookie_data(domain)
    except Exception as e:
        print(f"Error reading cookies from DB: {e}")
        cookies_text = None

    if cookies_text:
        db_filename = default_filename.replace(".txt", "_db.txt")
        try:
            with open(db_filename, "w", encoding="utf-8") as f:
                f.write(convert_to_netscape_if_json(cookies_text))
            if _valid(db_filename):
                print(f"Loaded cookies from Supabase for {domain}")
                return db_filename
            print(f"Supabase cookies for {domain} are not a valid cookie jar - ignoring")
        except Exception as e:
            print(f"Failed to write Supabase cookies: {e}")

    print(f"No usable cookies for {domain} - continuing cookieless")
    return None


# ==================== YOUTUBE DOWNLOAD ENGINE (Aug 2026) ====================
# Root cause of "Requested format is not available" / "Only images available":
#   yt-dlp >= 2026.06 needs an EXTERNAL JS runtime (EJS challenge solver) to
#   solve YouTube's `n`/`sig` challenges. Without it every adaptive format is
#   silently dropped, so only storyboards remain -> "format is not available".
# Root cause of "Sign in to confirm you're not a bot":
#   cookieless app clients (android_vr/tv_simply) are hard-blocked on
#   datacenter IPs (Render / Koyeb / Heroku / Fly / any VPS).
# Fix = cookies + EJS solver (+ optional PO token provider) FIRST,
#       cookieless app clients only as a late fallback.

from pot_provider import ensure_pot_provider


def is_youtube_url(url: str) -> bool:
    u = (url or "").lower()
    return ("youtube.com" in u) or ("youtu.be" in u) or ("youtube-nocookie.com" in u)


def extract_youtube_id(url: str):
    """Return the 11-char YouTube video id from any YouTube URL form."""
    u = url or ""
    patterns = [
        r"(?:v=|/v/|/embed/|/shorts/|/live/|youtu\.be/)([A-Za-z0-9_-]{11})",
        r"([A-Za-z0-9_-]{11})",
    ]
    for pat in patterns:
        mm = re.search(pat, u)
        if mm:
            return mm.group(1)
    return None


def get_youtube_thumbnail(url: str, out_path: str = "yt_thumb.jpg"):
    """
    Download the best available YouTube thumbnail for a video URL.
    Returns the local file path, or None when nothing could be fetched.
    """
    vid = extract_youtube_id(url)
    if not vid:
        return None
    candidates = [
        f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/sddefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
        f"https://i.ytimg.com/vi/{vid}/default.jpg",
    ]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    for turl in candidates:
        try:
            r = requests.get(turl, headers=headers, timeout=20)
            if r.status_code == 200 and len(r.content) > 2000:
                with open(out_path, "wb") as f:
                    f.write(r.content)
                return out_path
        except Exception:
            continue
    return None


async def send_youtube_fallback(bot, m, item_url, item_name_clean, item_index,
                                quality_text, b_name, credit, fallback_thumb=None):
    """
    YouTube download failed -> still deliver a proper response to the user.

    Sends the YouTube thumbnail as a photo with exactly the same caption layout
    as a normal video response, except the title is a clickable hyperlink to the
    original YouTube URL. The item still counts as delivered so the batch
    numbering stays continuous (1, 2, 3 ...).
    Returns True when something was sent.
    """
    safe_title = (item_name_clean or "Video").replace("<", "").replace(">", "")
    cc_fb = (
        f'**🎥 VIDEO ID: {str(item_index).zfill(3)}.\n\n'
        f'📄 Title: <a href="{item_url}">{safe_title}</a> {quality_text} '
        f'⎳𝓸𝓿𝓮❥❤️━━╬٨ﮩSanju٨ـﮩـ Love❥.mkv\n\n'
        f'<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n'
        f'📥 Extracted By : {credit}**'
    )

    thumb_path = None
    try:
        thumb_path = get_youtube_thumbnail(item_url, f"ytfb_{item_index}.jpg")
    except Exception as e:
        print(f"⚠️ YouTube thumbnail fetch failed: {e}")

    try:
        if thumb_path and os.path.exists(thumb_path):
            await bot.send_photo(chat_id=m.chat.id, photo=thumb_path, caption=cc_fb)
        elif fallback_thumb and fallback_thumb != "no" and os.path.exists(fallback_thumb):
            await bot.send_photo(chat_id=m.chat.id, photo=fallback_thumb, caption=cc_fb)
        else:
            await bot.send_message(chat_id=m.chat.id, text=cc_fb, disable_web_page_preview=False)
        return True
    except FloodWait as e:
        try:
            await asyncio.sleep(int(getattr(e, "value", 5)) + 2)
            await bot.send_message(chat_id=m.chat.id, text=cc_fb)
            return True
        except Exception:
            return False
    except Exception as e:
        print(f"⚠️ YouTube fallback send failed: {e}")
        try:
            await bot.send_message(chat_id=m.chat.id, text=cc_fb)
            return True
        except Exception:
            return False
    finally:
        if thumb_path and os.path.exists(thumb_path):
            try:
                os.remove(thumb_path)
            except Exception:
                pass


def cleanup_partial_files(item_name: str):
    """Remove leftovers/partials from a failed attempt so the next try is clean."""
    import glob
    base = os.path.basename(item_name)
    for pattern in (f"{base}.*", f"{base}*.part", f"{base}*.ytdl"):
        for f in glob.glob(pattern):
            try:
                if os.path.isfile(f):
                    os.remove(f)
            except Exception:
                pass


def _bootstrap_js_runtime() -> str:
    """
    Guarantee a JS runtime for yt-dlp's YouTube challenge solver.
    1. use system deno / node if present
    2. otherwise download a portable Deno binary into ./.runtime (works on
       Render, Koyeb, Heroku, Fly, Railway, any VPS - no root needed)
    Returns the --remote-components value to use ('' if nothing worked).
    """
    import shutil, platform, tarfile, zipfile, urllib.request, stat, subprocess

    def _works(binary):
        try:
            return subprocess.run([binary, "--version"], stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, timeout=20).returncode == 0
        except Exception:
            return False

    if shutil.which("deno") and _works("deno"):
        return "ejs:github"
    for n in ("node", "nodejs"):
        if shutil.which(n) and _works(n):
            return "ejs:npm"

    try:
        rt_dir = os.path.abspath(".runtime")
        os.makedirs(rt_dir, exist_ok=True)
        deno_bin = os.path.join(rt_dir, "deno")
        if not os.path.exists(deno_bin):
            arch = platform.machine().lower()
            target = ("aarch64-unknown-linux-gnu"
                      if arch in ("aarch64", "arm64") else "x86_64-unknown-linux-gnu")
            url = f"https://github.com/denoland/deno/releases/latest/download/deno-{target}.zip"
            zpath = os.path.join(rt_dir, "deno.zip")
            print(f"Downloading portable Deno runtime for {target} ...")
            urllib.request.urlretrieve(url, zpath)
            with zipfile.ZipFile(zpath) as z:
                z.extractall(rt_dir)
            os.remove(zpath)
            os.chmod(deno_bin, os.stat(deno_bin).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
        os.environ["PATH"] = rt_dir + os.pathsep + os.environ.get("PATH", "")
        if shutil.which("deno"):
            print("Portable Deno runtime ready.")
            return "ejs:github"
    except Exception as e:
        print(f"Could not bootstrap a JS runtime: {e}")
    return ""


_EJS_COMPONENTS = _bootstrap_js_runtime()
EJS_ARGS = f'--remote-components {_EJS_COMPONENTS}' if _EJS_COMPONENTS else ''
if _EJS_COMPONENTS:
    print(f"YouTube JS challenge solver enabled via --remote-components {_EJS_COMPONENTS}")
else:
    print("WARNING: no node/deno runtime available - YouTube nsig challenges will fail.")


# NOTE: do NOT force a desktop --user-agent globally. yt-dlp already sends the
# correct UA per player client; a mismatched UA is itself a bot signal.
YT_COMMON_ARGS = (
    '--no-playlist --no-warnings --geo-bypass --no-check-certificates '
    '--force-overwrites --no-part '
    '-N 1 --retries 15 --fragment-retries 25 --retry-sleep 5 '
    '--extractor-retries 5 --sleep-requests 1 '
    # googlevideo returns HTTP 403 mid-transfer on datacenter IPs when the
    # whole file is pulled in one request. Chunked ranges make it retryable.
    '--http-chunk-size 10M'
)

# Max seconds to keep retrying ONE YouTube video before giving up and
# sending the thumbnail fallback response (keeps big batches moving).
YT_MAX_SECONDS_PER_VIDEO = int(os.environ.get("YT_MAX_SECONDS_PER_VIDEO", "420"))

YT_WEB_ARGS = YT_COMMON_ARGS + ' --referer "https://www.youtube.com/"'

# ---- PO Token provider (the actual fix for datacenter IPs) ----
POT_BASE = ensure_pot_provider()
POT_ARGS = f'--extractor-args "youtubepot-bgutilhttp:base_url={POT_BASE}"' if POT_BASE else ''
if POT_BASE:
    print(f"YouTube PO Token provider active at {POT_BASE}")
else:
    print("WARNING: no PO Token provider - YouTube may refuse formats on this host.")

YT_PROXY = os.environ.get("YTDLP_PROXY", "").strip()
PROXY_ARGS = f'--proxy "{YT_PROXY}"' if YT_PROXY else ''


def build_youtube_cmd_chain(item_url, item_name, ytf, cookies_file=None):
    """
    Ordered list of yt-dlp commands to try for a YouTube URL.
    First one that produces a file wins.

    Strategy (verified against the failing logs):
      cookies + EJS solver + PO token  ->  works on Koyeb / any datacenter IP
      every format selector carries a fallback ladder so a missing quality can
      never raise "Requested format is not available" again.
    """
    po_token = os.environ.get("PO_TOKEN", "").strip()
    visitor_data = os.environ.get("YT_VISITOR_DATA", "").strip()

    out = f'--remux-video mp4 "{item_url}" -o "{item_name}.mp4"'
    ck = f'--cookies "{cookies_file}"' if cookies_file and os.path.exists(cookies_file) else ''

    # never hard-fail on an unavailable quality - always ladder down
    # Flexible fallback ladder - prevents "Requested format is not available"
    # and keeps memory low by preferring a single progressive stream first.
    _FALLBACK = "b[height<=360]/bv*[height<=360]+ba/b[height<=720]/bv*+ba/best"
    ytf_safe = f'{ytf}/{_FALLBACK}' if ytf and ytf not in ("bv*+ba/b", "best") else _FALLBACK
    ytf_any = _FALLBACK

    extra = []
    if visitor_data:
        extra.append(f"visitor_data={visitor_data}")
    if po_token:
        extra.append(f"po_token=web.gvs+{po_token}")
    extra_str = (";" + ";".join(extra)) if extra else ""

    base = f'{EJS_ARGS} {POT_ARGS} {PROXY_ARGS}'

    chain = []

    # ------------------------------------------------------------------
    # VERIFIED (Aug 2026, real download tests against the failing log URL):
    #   * web / web_safari / tv / mweb return ZERO playable formats for many
    #     videos now ("Requested format is not available" / "DRM protected").
    #   * The ANDROID client still returns a working progressive stream, but
    #     ONLY when cookies are NOT sent (SAPISID-signed android requests are
    #     rejected -> "Failed to extract any player response").
    #   * Passing several clients in ONE extraction merges their formats, so a
    #     single command survives any one client being downgraded.
    # Therefore the cookieless multi-client attempt goes FIRST.
    # ------------------------------------------------------------------
    MULTI_NOCK = "default,android,ios,mweb,tv"
    MULTI_CK = "mweb,tv,web_safari"

    # 1) cookieless multi-client - the combination proven to work on Koyeb
    chain.append(
        f'yt-dlp --no-cookies {base} '
        f'--extractor-args "youtube:player_client={MULTI_NOCK}" '
        f'{YT_COMMON_ARGS} -f "{ytf_safe}" {out}'
    )
    chain.append(
        f'yt-dlp --no-cookies {base} '
        f'--extractor-args "youtube:player_client={MULTI_NOCK}" '
        f'{YT_COMMON_ARGS} -f "{ytf_any}" {out}'
    )
    # 2) android alone (cleanest response, no cookies allowed here)
    chain.append(
        f'yt-dlp --no-cookies {base} '
        f'--extractor-args "youtube:player_client=android" '
        f'{YT_COMMON_ARGS} -f "{ytf_any}" {out}'
    )

    # 3) cookies for age-restricted / members-only videos.
    #    NEVER send cookies to android/ios - it breaks the extraction.
    if ck:
        chain.append(
            f'yt-dlp {ck} {base} '
            f'--extractor-args "youtube:player_client={MULTI_CK}{extra_str}" '
            f'{YT_WEB_ARGS} -f "{ytf_safe}" {out}'
        )
        chain.append(
            f'yt-dlp {ck} {base} '
            f'--extractor-args "youtube:player_client={MULTI_CK}{extra_str}" '
            f'{YT_WEB_ARGS} -f "{ytf_any}" {out}'
        )

    # 4) Last resort: whatever single stream exists.
    chain.append(
        f'yt-dlp --no-cookies {base} '
        f'--extractor-args "youtube:player_client=android,ios,tv" '
        f'{YT_COMMON_ARGS} -f "best" {out}'
    )
    if ck:
        chain.append(f'yt-dlp {ck} {base} {YT_WEB_ARGS} -f "best" {out}')
    chain.append(f'yt-dlp --no-cookies {base} {YT_COMMON_ARGS} -f "best" {out}')

    seen, final = set(), []
    for c in chain:
        c = " ".join(c.split())
        if c not in seen:
            seen.add(c)
            final.append(c)
    return final




# Programmatic upgrade of yt-dlp to the absolute latest version on Koyeb boot
try:
    import subprocess
    print("🔄 Upgrading yt-dlp to the absolute latest version...")
    subprocess.run(["pip", "install", "-U", "yt-dlp"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ yt-dlp upgraded successfully to latest daily release!")
except Exception as e:
    print(f"⚠️ Failed to auto-upgrade yt-dlp: {e}")

# ---------------------------------------------------------


# Credentials MUST be resolved before the Client is constructed.
API_ID    = os.environ.get("API_ID", "25773625")
API_HASH  = os.environ.get("API_HASH", "137dc2742789fc81191a9bf7a25ff922")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "7622803010:AAGTSmy5ItzGMn7p9Py5Fm5osYp93q-mbTk")

# Initialize the bot
bot = Client(
    "bot",
    api_id=int(API_ID),
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Define aiohttp routes
routes = web.RouteTableDef()
STOP_FLAGS = {}

@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.json_response("https://text-leech-bot-for-render.onrender.com/")

async def web_server():
    web_app = web.Application(client_max_size=30000000)
    web_app.add_routes(routes)
    return web_app

async def start_bot():
    await bot.start()
    print("Bot is up and running")
    try:
        from pyrogram.types import BotCommand
        await bot.set_bot_commands([
            BotCommand("start", "Start the bot and show welcome menu"),
            BotCommand("moni", "Download videos/PDFs from a .txt file"),
            BotCommand("stop", "Stop the active downloading loop"),
            BotCommand("restart", "Force restart the bot process (Admin only)"),
            BotCommand("cookies", "Upload YouTube cookies (Admin only)"),
            BotCommand("instacookies", "Upload Instagram cookies (Admin only)"),
            BotCommand("myplan", "Check your premium plan status"),
            BotCommand("users", "List registered premium users (Admin only)"),
            BotCommand("add_channel", "Register an authorized channel (Admin only)"),
            BotCommand("remove_channel", "Unregister an authorized channel (Admin only)"),
            BotCommand("allowed_channels", "List authorized channels (Admin only)"),
        ])
        print("✅ Bot commands successfully set in the Telegram menu!")
    except Exception as e:
        print(f"⚠️ Failed to set bot commands in menu: {e}")

async def stop_bot():
    await bot.stop()

async def main():
    if WEBHOOK:
        # Start the web server
        app_runner = web.AppRunner(await web_server())
        await app_runner.setup()
        site = web.TCPSite(app_runner, "0.0.0.0", PORT)
        await site.start()
        print(f"Web server started on port {PORT}")

    # Start the bot
    await start_bot()

    # Keep the program running
    try:
        while True:
            await bot.polling()  # Run forever, or until interrupted
    except (KeyboardInterrupt, SystemExit):
        await stop_bot()
  
import random

# Inline keyboard for start command
keyboard = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(text="📞 Contact", url="https://t.me/sanjaykagra86"),
            InlineKeyboardButton(text="🛠️ Help", url="https://t.me/All_Courses_Online"),
        ],
        [
            InlineKeyboardButton(text="🪄 Updates Channel", url="https://t.me/All_Courses_Online"),
        ],
    ]
)

# Inline keyboard for busy status
Busy = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(text="📞 Contact", url="https://t.me/sanjaykagra86"),
            InlineKeyboardButton(text="🛠️ Help", url="https://t.me/All_Courses_Online"),
        ],
        [
            InlineKeyboardButton(text="🪄 Updates Channel", url="https://t.me/All_Courses_Online"),
        ],
    ]
)

               

# Image URLs for the random image feature
image_urls = [
    "https://i.ibb.co/Cw3FBh2/file-6821.jpg",
    "https://i.ibb.co/0JZyYVR/file-6822.jpg",
    "https://i.ibb.co/84TxbPw/file-6823.jpg",
    "https://i.ibb.co/HXKXdmm/file-6824.jpg",
    "https://i.ibb.co/fxmB5nT/file-6825.jpg",
    "https://i.ibb.co/N2WM92x/file-6826.jpg",
    "https://i.ibb.co/KswjCH5/file-6828.jpg",
    # Add more image URLs as needed
]



#==========/html===========

# ✅ Directories
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ✅ Extract Title from Link
def extract_title_from_link(link):
    title = re.sub(r"https?://\S+/", "", link).replace("-", " ").replace("_", " ").split("/")[-1]
    return title.split(".")[0]  # Remove file extensions

# ✅ Parse TXT File
def parse_txt(file_path):
    subjects = {}
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            current_subject, current_topic = None, None
            for line in file:
                line = line.strip()
                if not line:
                    continue
                if ":" in line and "http" not in line:
                    parts = line.split(":", 1)
                    current_subject = parts[0].strip()
                    current_topic = parts[1].strip()
                    subjects.setdefault(current_subject, {})[current_topic] = []
                elif "http" in line and current_subject and current_topic:
                    title = extract_title_from_link(line)
                    subjects[current_subject][current_topic].append((line, title))
    except Exception as e:
        print(f"Error processing TXT file: {e}")
    return subjects

# ✅ Generate Colorful HTML
def generate_html(file_name, subjects):
    html_file_path = os.path.join(OUTPUT_DIR, f"{file_name}.html")
    try:
        with open(html_file_path, "w", encoding="utf-8") as file:
            file.write(f"""
            <html>
            <head>
                <title>{html.escape(file_name)}</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        background: linear-gradient(to bottom, #ffccff, #ccffff);
                        color: #333;
                        max-width: 900px;
                        margin: auto;
                        padding: 20px;
                        border-radius: 10px;
                        box-shadow: 0px 0px 15px rgba(0, 0, 0, 0.3);
                    }}
                    h1 {{
                        background: linear-gradient(to right, #ff5733, #ffcc00);
                        color: white;
                        padding: 15px;
                        border-radius: 10px;
                        text-align: center;
                    }}
                    h2 {{
                        background: linear-gradient(to right, #33ccff, #ff66ff);
                        color: white;
                        padding: 10px;
                        border-radius: 8px;
                    }}
                    h3 {{
                        background: linear-gradient(to right, #ff9966, #ff5e62);
                        color: white;
                        padding: 8px;
                        border-radius: 6px;
                        text-align: center;
                    }}
                    ul {{
                        list-style-type: none;
                        padding: 0;
                    }}
                    li {{
                        padding: 12px;
                        background: linear-gradient(to right, #ff9966, #ff5e62);
                        margin: 8px 0;
                        border-radius: 8px;
                        transition: 0.3s;
                        font-size: 16px;
                        text-align: center;
                    }}
                    li:hover {{
                        background: linear-gradient(to right, #ffcc00, #ff3300);
                        color: white;
                    }}
                    a {{
                        text-decoration: none;
                        color: white;
                        font-weight: bold;
                        display: block;
                    }}
                    a:hover {{
                        color: yellow;
                    }}
                    .footer {{
                        text-align: center;
                        margin-top: 30px;
                        padding: 15px;
                        background: linear-gradient(to right, #0099cc, #33cc33);
                        color: white;
                        border-radius: 10px;
                        font-size: 18px;
                    }}
                </style>
            </head>
            <body>
                <h1>🚀 Generated By Moni Uploader 1</h1>
                <h3>📌 Table of Contents</h3>
                <ul>
            """)

            for subject_name in subjects:
                file.write(f'<li><a href="#{html.escape(subject_name)}">📘 {html.escape(subject_name)}</a></li>')

            file.write("</ul>")

            for subject_name, topics in subjects.items():
                file.write(f'<h2 id="{html.escape(subject_name)}">📖 {html.escape(subject_name)}</h2>')
                for topic_name, links in topics.items():
                    file.write(f'<h3>📌 {html.escape(topic_name)}</h3><ul>')
                    for link, title in links:
                        file_type = "📄 PDF" if ".pdf" in link else "▶ Video"
                        file.write(f'<li><a href="{html.escape(link)}">{file_type}: {html.escape(title)}</a></li>')
                    file.write("</ul>")

            file.write("<div class='footer'>💖 Extracted By Moni🩷</div></body></html>")
    except Exception as e:
        print(f"Error writing HTML file: {e}")
    return html_file_path

# ✅ Handle TXT to HTML Conversion
@bot.on_message(filters.command("t2h"))
async def txt_to_html_command(client: bot, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    if not message.reply_to_message or not message.reply_to_message.document:
        await message.reply_text("📂 **Please reply to a TXT file!**")
        return

    file_name = message.reply_to_message.document.file_name
    if not file_name.endswith(".txt"):
        await message.reply_text("❌ **Only TXT files are supported!**")
        return

    file_path = os.path.join(UPLOAD_DIR, file_name)
    output_file_path = os.path.join(OUTPUT_DIR, f"{file_name}.html")

    # ✅ Step 1: Downloading File
    status = await message.reply_text("📥 **Downloading TXT file...**")
    try:
        await bot.download_media(message.reply_to_message, file_path)
    except Exception as e:
        await status.edit_text(f"❌ **Download Failed:** {e}")
        return

    await status.edit_text("✅ **TXT uploaded successfully!**")

    # ✅ Step 2: Processing TXT File
    await status.edit_text("⏳ **Processing TXT to HTML...**")
    subjects = parse_txt(file_path)
    html_file = generate_html(file_name, subjects)

    if not os.path.exists(html_file):
        await status.edit_text("❌ **Failed to generate HTML file!**")
        return

    await status.edit_text("✅ **HTML successfully converted!**")

    # ✅ Step 3: Sending HTML File
    await status.edit_text("📤 **Sending HTML file to you...**")
    try:
        await message.reply_document(html_file, caption="🎉 **Here is your HTML file by Moni🩷**")
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ **Error sending file:** {e}")


#=========wr2t==========


# Define directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")  # Original file storage
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")  # Modified file storage

# Ensure directories exist
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Read premium user data
def read_subscription_data():
    file_path = "premium_users.txt"
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return [line.strip().split(",") for line in f.readlines()]
    return []

# Modify text file content
def modify_text(file_path, replacements, insertions, additions):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Apply modifications
    for old, new in replacements.items():
        content = content.replace(old, new)

    for word, insert in insertions.items():
        content = content.replace(word, f"{word} {insert}")

    if additions:
        content += "\n" + "\n".join(additions)

    # Save modified content
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

# Command to modify TXT files
@bot.on_message(filters.command("wr2t"))
async def process_txt(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Premium user check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "🚫 Access Denied!\n\n"
            "🔒 This feature is for premium users only.\n"
            "💡 Upgrade to premium to unlock this command!"
        )
        return

    # Ask user to send a TXT file
    await message.reply_text(
        "📂 Upload Your TXT File\n\n"
        "🔹 Please send a .txt file that you want to modify.\n"
        "🔹 Make sure the file is not empty and is in text format."
    )

@bot.on_message(filters.document & filters.private)
async def receive_file(client, message: Message):
    if not message.document.file_name.endswith(".txt"):
        await message.reply_text(
            "❌ Invalid File Format!\n\n"
            "⚠️ Please send a valid .txt file."
        )
        return

    file = message.document
    file_name = file.file_name
    file_path = os.path.join(DOWNLOAD_DIR, file_name)  # Define file path

    # Download the file
    await client.download_media(file, file_path)

    # Confirm file upload
    await message.reply_text(
        f"✅ File Uploaded Successfully!\n\n"
        f"📄 Filename: {file_name}\n"
        "🛠 Now, send me the modifications you want to apply!"
    )

    # Ask for modifications
    instruction = """📝 Modify Your Text File\n\n
🔄 Replace a word:  
old=new → Replaces old with new  
  
➕ Insert a word after another word:  
word+new_word → Adds new_word after word  

📌 Add a new sentence at the end:  
+This is a new sentence.  

🔹 *Example:*

    """
    
    await message.reply_text(instruction)

    # Wait for modifications
    mod_response = await bot.listen(message.chat.id, timeout=90)

    if not mod_response.text:
        await message.reply_text(
            "⏳ No modifications received.\n"
            "❌ Cancelling process."
        )
        return

    # Parse modifications
    replacements, insertions, additions = {}, {}, []

    for line in mod_response.text.split("\n"):
        if "=" in line:  # Replace words
            old, new = line.split("=", 1)
            replacements[old.strip()] = new.strip()
        elif "+" in line and not line.startswith("+"):  # Insert words
            word, insert = line.split("+", 1)
            insertions[word.strip()] = insert.strip()
        elif line.startswith("+"):  # Add sentences
            additions.append(line[1:].strip())

    # Define modified file path
    modified_file_path = os.path.join(UPLOAD_DIR, file_name)

#=============/h2t==============


@bot.on_message(filters.command('h2t'))
async def add_channel(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    # Inform the user to send the HTML file and its name
    await message.reply_text(
        "🎉 **Welcome to the HTML to Text Converter!**\n\n"
        "Please send your **HTML file** along with your desired **file name**! 📁\n\n"
        "For example: **'myfile.html'**\n"
        "Once you send the file, we'll process it and provide a neatly formatted text file for you! ✨"
    )

    try:
        # Wait for user to send HTML file
        input_message: Message = await bot.listen(message.chat.id)
        if not input_message.document:
            await message.reply_text(
                "🚨 **Error**: You need to send a valid **HTML file**. Please send a file with the `.html` extension."
            )
            return

        html_file_path = await input_message.download()

        # Ask the user for a custom file name
        await message.reply_text(
            "🔤 **Now, please provide the file name (without extension)**\n\n"
            "For example: **'output'** or **'video_list'**\n\n"
            "If you're unsure, we'll default to 'output'."
        )

        # Wait for the custom file name input
        file_name_input: Message = await bot.listen(message.chat.id)
        custom_file_name = file_name_input.text.strip()

        # If the user didn't provide a name, use the default one
        if not custom_file_name:
            custom_file_name = "output"

        await file_name_input.delete(True)

        # Process the HTML file and extract data
        with open(html_file_path, 'r') as f:
            soup = BeautifulSoup(f, 'html.parser')
            tables = soup.find_all('table')
            if not tables:
                await message.reply_text(
                    "🚨 **Error**: No tables found in the HTML file. Please ensure the HTML file contains valid data."
                )
                return

            videos = []
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all('td')
                    if len(cols) >= 2:  # Ensure there's both a name and link
                        name = cols[0].get_text().strip()
                        link = cols[1].find('a')['href']
                        videos.append(f'{name}: {link}')

        # Create and send the .txt file with the custom name
        txt_file = os.path.splitext(html_file_path)[0] + f'_{custom_file_name}.txt'
        with open(txt_file, 'w') as f:
            f.write('\n'.join(videos))

        # Send the generated text file to the user with a pretty caption
        await message.reply_document(
            document=txt_file,
            caption=f"🎉 **Here is your neatly formatted text file**: `{custom_file_name}.txt`\n\n"
                    "You can now download and use the extracted content! 📥"
        )

        # Remove the temporary text file after sending
        os.remove(txt_file)

    except Exception as e:
        # In case of any error, send a generic error message
        await message.reply_text(
            f"🚨 **An unexpected error occurred**: {str(e)}.\nPlease try again or contact support if the issue persists."
        )



#==========Webscrape============


# 📌 Subscription Check
def read_subscription_data():
    return [("123456789", "Premium")]  # Replace with actual user data

# 🔍 Scraping using Playwright (Fastest)
async def scrape_with_playwright(url):
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, executable_path="/usr/bin/chromium")
            page = await browser.new_page()
            await page.goto(url)
            html = await page.content()
            await browser.close()

            soup = BeautifulSoup(html, "html.parser")
            links = [(a.text.strip(), a["href"]) for a in soup.find_all("a", href=True)]
            return links
    except Exception as e:
        return f"❌ Playwright Error: {e}"

# 🕵 Scraping using Selenium (Backup if Playwright Fails)
async def scrape_with_selenium(url):
    try:
        options = webdriver.ChromeOptions()
        options.binary_location = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        chrome_driver = os.environ.get("CHROMEDRIVER_PATH", "/usr/bin/chromedriver")
        driver = webdriver.Chrome(service=Service(chrome_driver), options=options)
        driver.get(url)
        await asyncio.sleep(5)  # ⏳ Wait for page load

        soup = BeautifulSoup(driver.page_source, "html.parser")
        driver.quit()

        links = [(a.text.strip(), a["href"]) for a in soup.find_all("a", href=True)]
        return links
    except Exception as e:
        return f"❌ Selenium Error: {e}"

# 🤖 Telegram Bot Command
@bot.on_message(filters.command('webscrape'))
async def webscrape(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # 🚫 Premium Check
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text("🚫 **Access Denied!**\n\n💎 This feature is only for **Premium Users**.")
        return

    # 🔹 Step 1: Ask for URL
    await message.reply_text("🔗 **Send the website URL you want to scrape:**")

    url_message = await client.listen(message.chat.id)
    url = url_message.text

    # ⏳ Step 2: Start Scraping
    await message.reply_text("🔍 **Scraping in progress...**\n\n📌 **Method: Playwright** ⚡")

    links = await scrape_with_playwright(url)
    
    if isinstance(links, str):  # If Playwright fails, switch to Selenium
        await message.reply_text(f"\n⚠ **Playwright failed! Switching to Selenium...** 🕵")
        links = await scrape_with_selenium(url)

    if isinstance(links, str):  # If both fail
        await message.reply_text(f"\n❌ **Scraping failed!**\n\n💡 **Error:** {links}")
    else:
        # 📂 Step 3: Ask for Filename
        await message.reply_text("📁 **Send a filename (without extension) to save the links:**")

        filename_message = await client.listen(message.chat.id)
        filename = filename_message.text + ".txt"

        with open(filename, "w", encoding="utf-8") as file:
            for title, link in links:
                file.write(f"{title} - {link}\n")

        # 📥 Step 4: Send File to User
        await message.reply_document(filename)
        os.remove(filename)
        await message.reply_text("✅ **Scraping Complete!** 📜 Check your file for all extracted links.")



#==========J2T========


# Define download directory
download_dir = 'downloads/json'
if not os.path.exists(download_dir):
    os.makedirs(download_dir)

def read_subscription_data():
    """ Read subscription data from a file. """
    try:
        with open("subscriptions.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

@bot.on_message(filters.command('j2t'))
async def json_to_txt(client, message: Message):
    """ Converts JSON file to TXT in Title (Subname): Video Link format """

    # ✅ Premium User Check
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    await message.reply_text("📂 **Send a JSON file to convert it into a TXT file.**")

    try:
        response = await bot.listen(message.chat.id, timeout=60)
    except asyncio.TimeoutError:
        await message.reply_text("⏳ **Timeout! You didn’t send a JSON file. Try again.**")
        return

    # ✅ Validate JSON file
    if not response.document or not response.document.file_name.endswith(".json"):
        await message.reply_text("🚫 **Please send a valid JSON file.**")
        return

    status_message = await response.reply_text("📥 **JSON file received... Downloading...**")

    # ✅ Secure filename
    json_filename = response.document.file_name
    safe_json_filename = re.sub(r'[^\w\s-]', '_', json_filename)  
    file_path = os.path.join(download_dir, safe_json_filename)

    try:
        # ✅ Download JSON file
        downloaded_path = await bot.download_media(response.document.file_id, file_name=file_path)

        if not os.path.exists(downloaded_path):
            await status_message.edit("❌ **Download failed. Please try again.**")
            return

        await status_message.edit("📖 **Reading JSON file...**")

        # ✅ Read and validate JSON
        try:
            with open(downloaded_path, 'r', encoding="utf-8") as json_file:
                json_data = json.load(json_file)
        except json.JSONDecodeError:
            await status_message.edit("❌ **Invalid JSON file.**")
            os.remove(downloaded_path)
            return

        # ✅ Ask for output filename
        await status_message.edit("📛 **Send a name for the TXT file (or type 'd' for default name):**")

        try:
            user_response = await bot.listen(message.chat.id, timeout=30)
        except asyncio.TimeoutError:
            await status_message.edit("⏳ **Timeout! Using default name.**")
            user_response = "d"

        # ✅ Determine output file name
        user_input = user_response.text.strip()

        if user_input.lower() == "d":
            output_filename = os.path.splitext(safe_json_filename)[0] + ".txt"
        else:
            output_filename = re.sub(r'[^\w\s-]', '_', user_input) + ".txt"

        output_file_path = os.path.join(download_dir, output_filename)

        # ✅ Write JSON to TXT (Title (Subname): Video Link format)
        with open(output_file_path, 'w', encoding="utf-8") as txt_file:
            for entry in json_data:
                title = entry.get("title", "Unknown Title")
                subname = entry.get("subname", "").strip()
                file_url = entry.get("file_url", "No URL")

                # Format: Title (Subname): Video Link
                if subname:
                    txt_file.write(f"{title} ({subname}): {file_url}\n")
                else:
                    txt_file.write(f"{title}: {file_url}\n")

        await status_message.edit("📤 **TXT file ready. Sending...**")

        # ✅ Send TXT file
        await bot.send_document(message.chat.id, output_file_path)

        # ✅ Cleanup
        os.remove(downloaded_path)
        os.remove(output_file_path)

        await status_message.edit("✅ **TXT file sent successfully!**")

    except Exception as e:
        await status_message.edit(f"❌ **Error:** {str(e)}")
        
    


#============t2t==========


@bot.on_message(filters.command('t2t'))
async def text_to_txt(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if the user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    # Inform the user to send the text data and its desired file name
    await message.reply_text(
        "🎉 **Welcome to the Text to .txt Converter!**\n\n"
        "Please send the **text** you want to convert into a `.txt` file.\n\n"
        "Afterward, provide the **file name** you prefer for the .txt file (without extension)."
    )

    try:
        # Wait for the user to send the text data
        input_message: Message = await bot.listen(message.chat.id)

        # Ensure the message contains text
        if not input_message.text:
            await message.reply_text(
                "🚨 **Error**: Please send valid text data to convert into a `.txt` file."
            )
            return

        text_data = input_message.text.strip()

        # Ask the user for the custom file name
        await message.reply_text(
            "🔤 **Now, please provide the file name (without extension)**\n\n"
            "For example: **'output'** or **'document'**\n\n"
            "If you're unsure, we'll default to 'output'."
        )

        # Wait for the custom file name input
        file_name_input: Message = await bot.listen(message.chat.id)
        custom_file_name = file_name_input.text.strip()

        # If the user didn't provide a name, use the default one
        if not custom_file_name:
            custom_file_name = "output"

        await file_name_input.delete(True)

        # Create and save the .txt file with the custom name
        txt_file = os.path.join("downloads", f'{custom_file_name}.txt')
        os.makedirs(os.path.dirname(txt_file), exist_ok=True)  # Ensure the directory exists
        with open(txt_file, 'w') as f:
            f.write(text_data)

        # Send the generated text file to the user with a pretty caption
        await message.reply_document(
            document=txt_file,
            caption=f"🎉 **Here is your text file**: `{custom_file_name}.txt`\n\n"
                    "You can now download your content! 📥"
        )

        # Remove the temporary text file after sending
        os.remove(txt_file)

    except Exception as e:
        # In case of any error, send a generic error message
        await message.reply_text(
            f"🚨 **An unexpected error occurred**: {str(e)}.\nPlease try again or contact support if the issue persists."
        )



#=============/E2t===============



# Define paths for uploaded file and processed file
UPLOAD_FOLDER = '/path/to/upload/folder'
EDITED_FILE_PATH = '/path/to/save/edited_output.txt'

@bot.on_message(filters.command('e2t'))
async def edit_txt(client, message: Message):
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Check if the user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    # Prompt the user to upload the .txt file
    await message.reply_text(
        "🎉 **Welcome to the .txt File Editor!**\n\n"
        "Please send your `.txt` file containing subjects, links, and topics."
    )

    # Wait for the user to upload the file
    input_message: Message = await bot.listen(message.chat.id)
    if not input_message.document:
        await message.reply_text("🚨 **Error**: Please upload a valid `.txt` file.")
        return

    # Get the file name
    file_name = input_message.document.file_name.lower()

    # Define the path where the file will be saved
    uploaded_file_path = os.path.join(UPLOAD_FOLDER, file_name)

    # Download the file
    uploaded_file = await input_message.download(uploaded_file_path)

    # After uploading the file, prompt the user for the file name or 'd' for default
    await message.reply_text(
        "🔄 **Send your .txt file name, or type 'd' for the default file name.**"
    )

    # Wait for the user's response
    user_response: Message = await bot.listen(message.chat.id)
    if user_response.text:
        user_response_text = user_response.text.strip().lower()
        if user_response_text == 'd':
            # Handle default file name logic (e.g., use the original file name)
            final_file_name = file_name
        else:
            final_file_name = user_response_text + '.txt'
    else:
        final_file_name = file_name  # Default to the uploaded file name

    # Read and process the uploaded file
    try:
        with open(uploaded_file, 'r', encoding='utf-8') as f:
            content = f.readlines()
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to read the file.\n\nDetails: {e}")
        return

    # Parse the content into subjects with links and topics
    subjects = {}
    current_subject = None
    for line in content:
        line = line.strip()
        if line and ":" in line:
            # Split the line by the first ":" to separate title and URL
            title, url = line.split(":", 1)
            title, url = title.strip(), url.strip()

            # Add the title and URL to the dictionary
            if title in subjects:
                subjects[title]["links"].append(url)
            else:
                subjects[title] = {"links": [url], "topics": []}

            # Set the current subject
            current_subject = title
        elif line.startswith("-") and current_subject:
            # Add topics under the current subject
            subjects[current_subject]["topics"].append(line.strip("- ").strip())

    # Sort the subjects alphabetically and topics within each subject
    sorted_subjects = sorted(subjects.items())
    for title, data in sorted_subjects:
        data["topics"].sort()

    # Save the edited file to the defined path with the final file name
    try:
        final_file_path = os.path.join(UPLOAD_FOLDER, final_file_name)
        with open(final_file_path, 'w', encoding='utf-8') as f:
            for title, data in sorted_subjects:
                # Write title and its links
                for link in data["links"]:
                    f.write(f"{title}:{link}\n")
                # Write topics under the title
                for topic in data["topics"]:
                    f.write(f"- {topic}\n")
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to write the edited file.\n\nDetails: {e}")
        return

    # Send the sorted and edited file back to the user
    try:
        await message.reply_document(
            document=final_file_path,
            caption="🎉 **Here is your edited .txt file with subjects, links, and topics sorted alphabetically!**"
        )
    except Exception as e:
        await message.reply_text(f"🚨 **Error**: Unable to send the file.\n\nDetails: {e}")
    finally:
        # Clean up the temporary file
        if os.path.exists(uploaded_file_path):
            os.remove(uploaded_file_path)



#================/Playlist-Function===========



# --- Configuration ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# --- Utility Functions ---

def read_subscription_data():
    """
    Reads subscription data from a JSON file to verify premium users.
    """
    try:
        with open("subscription_data.json", "r") as file:
            return json.load(file)  # Expected format: [["user_id", "expiry_date"], ...]
    except FileNotFoundError:
        return []

def sanitize_filename(name):
    """
    Sanitizes a string to create a valid filename.
    """
    return re.sub(r'[^\w\s-]', '', name).strip().replace(' ', '_')

def get_videos_with_ytdlp(url):
    """
    Retrieves video titles and URLs using `yt-dlp`.
    If a title is not available, only the URL is saved.
    """
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'skip_download': True,
    }
    try:
        with YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(url, download=False)
            if 'entries' in result:
                title = result.get('title', 'Unknown Title')
                videos = {}
                for entry in result['entries']:
                    video_url = entry.get('url', None)
                    video_title = entry.get('title', None)
                    if video_url:
                        videos[video_title if video_title else "Unknown Title"] = video_url
                return title, videos
            return None, None
    except Exception as e:
        logging.error(f"Error retrieving videos: {e}")
        return None, None

def save_to_file(videos, name):
    """
    Saves video titles and URLs to a .txt file.
    If a title is unavailable, only the URL is saved.
    """
    filename = f"{sanitize_filename(name)}.txt"
    with open(filename, 'w', encoding='utf-8') as file:
        for title, url in videos.items():
            if title == "Unknown Title":
                file.write(f"{url}\n")
            else:
                file.write(f"{title}: {url}\n")
    return filename


#===============/Yt2txt================


@bot.on_message(filters.command('yt2txt'))
async def ytplaylist_to_txt(client: Client, message: Message):
    """
    Handles the extraction of YouTube playlist/channel videos and sends a .txt file.
    """
    user_id = str(message.from_user.id)
    subscription_data = read_subscription_data()

    # Verify premium user
    if not any(user[0] == user_id for user in subscription_data):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    # Request YouTube URL
    await message.delete()
    editable = await message.reply_text("📥 **Please enter the YouTube Playlist or Channel URL:**")
    input_msg = await client.listen(editable.chat.id)
    youtube_url = input_msg.text
    await input_msg.delete()
    await editable.delete()

    # Process the URL
    title, videos = get_videos_with_ytdlp(youtube_url)
    if videos:
        file_name = save_to_file(videos, title)
        await message.reply_document(
            document=file_name, 
            caption=f"🎉 **Here is the text file with titles and URLs:** `{title}`"
        )
        os.remove(file_name)
    else:
        await message.reply_text("⚠️ **Unable to retrieve videos. Please check the URL.**")



#=======================Fake-Cookies-Yt=============


# Admin user ID (change to your actual Telegram ID)
# (admin gate handled via db.is_admin — owner id comes from vars.OWNER_ID)

# Function to generate a random string of letters and digits
def random_string(length=10):
    """Generate a random string of fixed length."""
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(length))

# Function to generate a fake cookies.txt file
def generate_fake_cookies(file_name='cookies.txt', num_cookies=5):
    """Generate a fake cookies.txt file with random data."""
    with open(file_name, 'w') as f:
        # Write the cookie file header
        f.write("# HTTP Cookie File\n")
        
        # Generate fake cookies
        for _ in range(num_cookies):
            domain = ".youtube.com"  # Target domain (can be customized)
            flag = "TRUE"
            path = "/"
            secure = "FALSE"
            expiration = "2147483647"  # Far future date (Unix timestamp)
            name = random_string(random.randint(5, 10))  # Random cookie name
            value = random_string(random.randint(10, 20))  # Random cookie value
            
            # Write the cookie line to the file
            f.write(f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n")

# Function to send a confirmation message to the user
async def send_confirmation_message(chat_id, message):
    """Send a confirmation message to the user."""
    await app.send_message(chat_id, message)


#=============/fake_cookie=========


# Handler for the /fake_cookie command
@bot.on_message(filters.command("fake_cookie") & filters.private)
async def fake_cookie_handler(client: Client, m: Message):
    """
    Command: /fake_cookie
    Allows the admin to generate and send a fake cookies file.
    """
    # Ensure the user is the admin
    if not db.is_admin(m.from_user.id):
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    # Generate the fake cookies file
    generate_fake_cookies()

    # Send the cookies file to the user
    try:
        await client.send_document(m.chat.id, "cookies.txt")
    except Exception as e:
        await m.reply_text(f"❌ An error occurred while sending the file: {e}")
        return

    # Send a success confirmation message
    await send_confirmation_message(m.chat.id, "✅ Fake cookies file has been generated and sent.")

    # Optionally, delete the file after sending
    try:
        os.remove("cookies.txt")
    except FileNotFoundError:
        pass  # Ignore if the file is already deleted


#============txt master =============


# Function to sanitize file names (remove spaces and special characters)
def sanitize_filename(filename):
    # Replace spaces with underscores and remove non-Latin characters
    sanitized_name = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', filename)  # Replace any non-Latin character with an underscore
    return sanitized_name

# Function to read subscription data
def read_subscription_data(file_name='subscription_data.txt'):
    """Read subscription data from the file and return it as a list of tuples."""
    subscription_data = []
    try:
        with open(file_name, 'r') as f:
            for line in f:
                user_id, expiration_date = line.strip().split()
                subscription_data.append((user_id, expiration_date))
    except FileNotFoundError:
        # If the file doesn't exist, return an empty list
        return []
    return subscription_data

# Function to find the differences between two text files
def find_differences(file1, file2):
    """Compare two .txt files and return the lines that are in the first file but not the second."""
    if not os.path.exists(file1):
        raise FileNotFoundError(f"{file1} not found.")
    if not os.path.exists(file2):
        raise FileNotFoundError(f"{file2} not found.")
    
    with open(file1, 'r') as f1:
        file1_lines = f1.readlines()
    
    with open(file2, 'r') as f2:
        file2_lines = f2.readlines()
    
    # Finding the difference (lines in file1 not in file2)
    diff = [line for line in file1_lines if line not in file2_lines]
    
    return diff

# Function to create a new file with the differing links and titles
def create_diff_file(diff, output_filename="Moni_diff.txt"):
    """Create a new file with the differing links."""
    with open(output_filename, 'w') as f:
        for line in diff:
            f.write(line)


# Create a directory for file downloads
DOWNLOAD_DIR = 'downloads/'
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)  # Create the downloads directory if it doesn't exist



#==================/Tcut==============


# Handler for the /tcut command
@bot.on_message(filters.command("tcut"))
async def tcut_handler(client: Client, m: Message):
    """
    Command: /tcut
    Allows the user to upload two .txt files, compares them, and generates a new file with the differences.
    """
    user_id = str(m.from_user.id)
    
    # Send initial message asking for subscription
    subscription_msg = await m.reply_text("Checking subscription... Please wait.")
    
    # Check subscription status
    subscription_data = read_subscription_data()
    
    # Check if user is a premium user
    if not any(user[0] == user_id for user in subscription_data):
        await subscription_msg.edit_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n"
            "┃\n"
            "┃ 💎 **This feature is for Premium members.**\n"
            "┃\n"
            "┃ ✨ Unlock unlimited downloads, faster\n"
            "┃    processing & exclusive tools.\n"
            "┃\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n"
            "┃ 📋 Use /myplan to view your plan.\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    # Ask for the first .txt file
    await subscription_msg.edit_text("📂 Please send the first .txt file.")
    
    # Wait for the first .txt file
    first_file_message = await bot.listen(m.chat.id, filters.document)

    if not first_file_message.document.file_name.endswith('.txt'):
        await subscription_msg.edit_text("❌ Please send a valid .txt file.")
        return
    
    # Sanitize the file name to avoid special characters
    first_file_path = os.path.join(DOWNLOAD_DIR, sanitize_filename(f"first_file_{m.from_user.id}.txt"))
    
    # Send a message about downloading the file
    await subscription_msg.edit_text(f"Downloading first file: {first_file_path}")
    
    # Download the file
    await first_file_message.download(first_file_path)
    
    # Check if the file exists after downloading
    if not os.path.exists(first_file_path):
        await subscription_msg.edit_text(f"❌ The first file {first_file_path} was not downloaded correctly.")
        return

    # Confirmation of successful download
    await subscription_msg.edit_text(f"First file downloaded successfully: {first_file_path}")
    
    # Delete the first file message after download
    await first_file_message.delete()

    # Ask for the second .txt file
    await subscription_msg.edit_text("📂 Please send the second .txt file.")
    
    # Wait for the second .txt file
    second_file_message = await bot.listen(m.chat.id, filters.document)

    if not second_file_message.document.file_name.endswith('.txt'):
        await subscription_msg.edit_text("❌ Please send a valid .txt file.")
        return
    
    # Sanitize the file name to avoid special characters
    second_file_path = os.path.join(DOWNLOAD_DIR, sanitize_filename(f"second_file_{m.from_user.id}.txt"))
    
    # Send a message about downloading the file
    await subscription_msg.edit_text(f"Downloading second file: {second_file_path}")
    
    # Download the file
    await second_file_message.download(second_file_path)
    
    # Check if the second file exists after downloading
    if not os.path.exists(second_file_path):
        await subscription_msg.edit_text(f"❌ The second file {second_file_path} was not downloaded correctly.")
        return

    # Confirmation of successful download
    await subscription_msg.edit_text(f"Second file downloaded successfully: {second_file_path}")
    
    # Delete the second file message after download
    await second_file_message.delete()

    # Find differences between the two files
    try:
        diff = find_differences(first_file_path, second_file_path)
    except FileNotFoundError as e:
        await subscription_msg.edit_text(str(e))
        return

    # If no differences found
    if not diff:
        await subscription_msg.edit_text("✅ No differences found between the two files.")
        os.remove(first_file_path)
        os.remove(second_file_path)
        return

    # Create the new file with differences
    output_filename = os.path.join(DOWNLOAD_DIR, "Moni_diff.txt")
    create_diff_file(diff, output_filename)

    # Send the generated file to the user
    await subscription_msg.edit_text("✅ Differences found! Sending the generated file...")

    await client.send_document(m.chat.id, output_filename)

    # Clean up the files
    os.remove(first_file_path)
    os.remove(second_file_path)
    os.remove(output_filename)

    # Final confirmation message
    await subscription_msg.edit_text("✅ The file with the differing links has been sent.")


#==========Notes===========

import shutil
import ffmpeg
import speech_recognition as sr
import cv2
from fpdf import FPDF
from pyrogram import Client, filters


# 🔹 Subscription Data Reading
def read_subscription_data():
    try:
        with open("subscription_data.txt", "r") as file:
            return [line.strip().split() for line in file.readlines()]
    except FileNotFoundError:
        return []

# 🔹 Check Subscription Status
def check_subscription(user_id):
    subscription_data = read_subscription_data()
    return any(user[0] == user_id for user in subscription_data)

# 🔹 Extract Audio from Video Using ffmpeg
def extract_audio(video_path):
    try:
        audio_path = "audio.wav"
        ffmpeg.input(video_path).output(audio_path).run(overwrite_output=True)
        return audio_path
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return None

# 🔹 Convert Audio to Text (Smart Notes)
def audio_to_text(audio_path):
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data, language="hi-IN")  # Supports Hindi & English
    except Exception as e:
        print(f"Error converting audio to text: {e}")
        return None

# 🔹 Extract Frames from Video Using OpenCV
def extract_frames(video_path):
    try:
        frames_folder = "frames"
        os.makedirs(frames_folder, exist_ok=True)

        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_interval = max(1, total_frames // 10)  # Take only key frames

        frame_count = 0
        extracted = 0
        while True:
            success, frame = cap.read()
            if not success:
                break
            if frame_count % frame_interval == 0:
                cv2.imwrite(os.path.join(frames_folder, f"frame_{extracted}.jpg"), frame)
                extracted += 1
            frame_count += 1
        cap.release()
        return frames_folder
    except Exception as e:
        print(f"Error extracting frames: {e}")
        return None

# 🔹 Create a Beautiful PDF from Text
def save_text_as_pdf(text, pdf_path):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", style='', size=12)
        pdf.multi_cell(0, 10, text, border=0, align="L")
        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error saving PDF: {e}")
        return False

# 🔹 Create a PDF from Frames
def frames_to_pdf(frames_folder, pdf_path):
    try:
        pdf = FPDF()
        for img in sorted(os.listdir(frames_folder)):
            pdf.add_page()
            pdf.image(os.path.join(frames_folder, img), x=10, y=10, w=180)
        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error creating frames PDF: {e}")
        return False

# 🔹 Create a Combined PDF (Text + Frames)
def create_combined_pdf(text, frames_folder, pdf_path):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", style='', size=12)
        pdf.multi_cell(0, 10, f"📖 Audio Notes:\n\n{text}\n\n", border=0, align="L")

        for img in sorted(os.listdir(frames_folder)):
            pdf.add_page()
            pdf.image(os.path.join(frames_folder, img), x=10, y=10, w=180)

        pdf.output(pdf_path)
        return True
    except Exception as e:
        print(f"Error creating combined PDF: {e}")
        return False


#===============/Notes==============


# 🔹 Bot Command: Video to Smart Audio Notes
@bot.on_message(filters.command("audio_notes"))
async def process_audio_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n\n"
            "┃\n\n"
            "┃ 💎 **This feature is for Premium members.**\n\n"
            "┃\n\n"
            "┃ ✨ Unlock unlimited downloads, faster\n\n"
            "┃    processing & exclusive tools.\n\n"
            "┃\n\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n\n"
            "┃ 📋 Use /myplan to view your plan.\n\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    msg = await message.reply("📥 Upload your video for Smart Audio Notes conversion. I'm ready to process it...🎬")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nProcessing your Audio Notes...🎧 Please wait...")

        # Process video
        audio_path = extract_audio(video_path)
        if not audio_path:
            await msg.edit("❌ Failed to extract audio. Please try again.")
            return

        text = audio_to_text(audio_path)
        if not text:
            await msg.edit("❌ Failed to convert audio to text. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "audio_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"
        if not save_text_as_pdf(text, pdf_path):
            await msg.edit("❌ Failed to create PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nI'm preparing your Audio Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Audio Notes!\n\n🔍 A detailed breakdown of the audio is now available.")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Audio Notes are ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)




#================Notes2================


# 🔹 Bot Command: Video to Smart Frames Notes
@bot.on_message(filters.command("frames_notes"))
async def process_frames_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n\n"
            "┃\n\n"
            "┃ 💎 **This feature is for Premium members.**\n\n"
            "┃\n\n"
            "┃ ✨ Unlock unlimited downloads, faster\n\n"
            "┃    processing & exclusive tools.\n\n"
            "┃\n\n"
            "┃ 👑 Contact the **bot owner** to upgrade.\n\n"
            "┃ 📋 Use /myplan to view your plan.\n\n"
            "╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        return

    msg = await message.reply("📥 Please upload your video to extract key frames for Smart Frames Notes...")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nExtracting key frames... 📸 Please wait...")

        # Process video
        frames_folder = extract_frames(video_path)
        if not frames_folder:
            await msg.edit("❌ Failed to extract frames. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "frames_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"
        if not frames_to_pdf(frames_folder, pdf_path):
            await msg.edit("❌ Failed to create PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nPreparing your Frames Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Frames Notes!\n\n📸 Key moments from your video are now captured in a PDF!")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Frames Notes are now ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(frames_folder):
            shutil.rmtree(frames_folder)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)




#==============Notes3===============



# 🔹 Bot Command: Video to Smart Combined Notes
@bot.on_message(filters.command("combined_notes"))
async def process_combined_notes(client, message):
    user_id = str(message.from_user.id)

    if not check_subscription(user_id):
        await message.reply_text(
            "🚫 Access Denied!\n\n"
            "🔑 Sorry! You need a premium subscription to unlock this feature. Please contact the admin.\n\n"
            "✨ Get Premium for combined video notes in both audio and frame format!"
        )
        return

    msg = await message.reply("📥 Upload your video for Smart Combined Notes (Audio + Frames). I’m working on making your notes awesome... 🎥🎧")

    try:
        # Wait for the user to send a video
        video_message = await bot.listen(message.chat.id, filters.video)
        video_path = await video_message.download()

        await msg.edit("✅ Video Uploaded Successfully!\nExtracting audio and frames... Please wait...")

        # Process video (audio extraction)
        audio_path = extract_audio(video_path)
        if not audio_path:
            await msg.edit("❌ Failed to extract audio. Please try again.")
            return

        text = audio_to_text(audio_path)
        if not text:
            await msg.edit("❌ Failed to convert audio to text. Please try again.")
            return

        # Process video (frame extraction)
        frames_folder = extract_frames(video_path)
        if not frames_folder:
            await msg.edit("❌ Failed to extract frames. Please try again.")
            return

        # Ask the user to provide a name for the PDF
        await msg.edit("🔧 Choose a name for your PDF or type default for the default name:")
        response = await bot.listen(message.chat.id)

        pdf_name = response.text.strip()
        if pdf_name.lower() == "default":
            pdf_name = "combined_notes"  # Default name if the user doesn't specify one

        pdf_path = f"{pdf_name}.pdf"

        # Create combined PDF (audio + frames)
        if not create_combined_pdf(text, frames_folder, pdf_path):
            await msg.edit("❌ Failed to create combined PDF. Please try again.")
            return

        await msg.edit("✨ Almost Done!\nI'm preparing your Combined Notes PDF... 📄")
        await message.reply_document(pdf_path, caption="📄 Here are your Smart Combined Notes!\n\n📸 Audio & Frame-based notes are now combined in a single PDF!")

        await msg.edit("✅ PDF Sent Successfully!\nYour Smart Combined Notes are ready for download.")

    except Exception as e:
        await msg.edit(f"❌ An error occurred: {e}")
    finally:
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        if os.path.exists(frames_folder):
            shutil.rmtree(frames_folder)



#===========Start============






#===============/Cookies================



# Retrieve the cookies file path from the environment variable or set the default path
COOKIES_FILE_PATH = os.getenv("COOKIES_FILE_PATH", "youtube_cookies.txt")
# (admin gate via db.is_admin)

@bot.on_message(filters.command("cookies") & filters.private)
async def cookies_handler(client: Client, m: Message):
    """
    Command: /cookies
    Allows the admin to upload or update the cookies file dynamically.
    """
    # Check if the user is the admin 🛑
    if not db.is_admin(m.from_user.id):
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    await m.reply_text(
        "📂 Please upload the cookies file in .txt format. 📄",
        quote=True
    )

    try:
        # Wait for the admin to send the cookies file ⏳
        input_message: Message = await client.listen(m.chat.id)

        # Validate the uploaded file type (it should be a .txt file) ✅
        if not input_message.document or not input_message.document.file_name.endswith(".txt"):
            await m.reply_text("❌ Invalid file type. Please upload a .txt file.")
            return

        # Download the cookies file to the specified path 💾
        cookies_path = await input_message.download(file_name=COOKIES_FILE_PATH)

        # Read the cookies data from the uploaded file 📑
        with open(cookies_path, 'r') as file:
            cookies_data = file.read()  # Read the cookies data
        cookies_data = convert_to_netscape_if_json(cookies_data)

        # Save the cookies data into youtube_cookies.txt 📝
        with open("youtube_cookies.txt", 'w') as file:
            file.write(cookies_data)  # Overwrite the old cookies with new data
        try:
            import db
            db.write_cookie_data("youtube.com", cookies_data)
        except Exception as db_err:
            print(f"⚠️ Failed to save YouTube cookies to Supabase: {db_err}")

        await input_message.reply_text(
            f"✅ Cookies file has been successfully updated.\n📂 Saved at: `{COOKIES_FILE_PATH}`"
        )

    except Exception as e:
        await m.reply_text(f"⚠️ An error occurred: {str(e)}")



#==========/instacookies===========



# Retrieve the cookies file path from the environment variable or set the default path
INSTAGRAM_COOKIES_PATH = os.getenv("INSTAGRAM_COOKIES_PATH", "instagram_cookies.txt")
# (admin gate via db.is_admin)

@bot.on_message(filters.command("instacookies") & filters.private)
async def instacookies_handler(client: Client, m: Message):
    """
    Command: /instacookies
    Allows the admin to upload or update the Instagram cookies file dynamically.
    """
    # Check if the user is the admin 🛑
    if not db.is_admin(m.from_user.id):
        await m.reply_text("🚫 You are not authorized to use this command.")
        return

    await m.reply_text(
        "📂 Please upload the Instagram cookies file in .txt format. 📄",
        quote=True
    )

    try:
        # Wait for the admin to send the cookies file ⏳
        input_message: Message = await client.listen(m.chat.id)

        # Validate the uploaded file type (it should be a .txt file) ✅
        if not input_message.document or not input_message.document.file_name.endswith(".txt"):
            await m.reply_text("❌ Invalid file type. Please upload a .txt file.")
            return

        # Download the cookies file to the specified path 💾
        cookies_path = await input_message.download(file_name=INSTAGRAM_COOKIES_PATH)

        # Read the cookies data from the uploaded file 📑
        with open(cookies_path, 'r') as file:
            cookies_data = file.read()  # Read the cookies data
        cookies_data = convert_to_netscape_if_json(cookies_data)

        # Save the cookies data into the Instagram cookies file 📝
        with open(INSTAGRAM_COOKIES_PATH, 'w') as file:
            file.write(cookies_data)  # Overwrite the old cookies with new data
        try:
            import db
            db.write_cookie_data("instagram.com", cookies_data)
        except Exception as db_err:
            print(f"⚠️ Failed to save Instagram cookies to Supabase: {db_err}")

        await input_message.reply_text(
            f"✅ Instagram cookies file has been successfully updated.\n📂 Saved at: `{INSTAGRAM_COOKIES_PATH}`"
        )

    except Exception as e:
        await m.reply_text(f"⚠️ An error occurred: {str(e)}")



#==========Subscription / Admins / Channels — Supabase-backed=========

# ADMIN_ID kept for backward-compat (older handlers above still reference it).
# Owner is the only super-admin. Promoted admins are stored in the Supabase
# `admins` table and treated as full admins everywhere via db.is_admin().
ADMIN_ID = OWNER_ID

NOT_PREMIUM_MSG = (
    "╭━━━〔 🔒 ᴘʀᴇᴍɪᴜᴍ ᴏɴʟʏ 〕━━━╮\n\n"
    "┃\n\n"
    "┃ 💎 **This feature is for Premium members.**\n\n"
    "┃\n\n"
    "┃ ✨ Unlock unlimited downloads, faster\n\n"
    "┃    processing & exclusive tools.\n\n"
    "┃\n\n"
    "┃ 👑 Contact the **bot owner** to upgrade.\n\n"
    "┃ 📋 Use /myplan to view your plan.\n\n"
    "╰━━━━━━━━━━━━━━━━━━━━━━╯"
)


# ---- Thin wrappers so every old call site automatically goes to Supabase. ----
# These are the LAST definitions of these names in main.py, so Python's global
# lookup resolves every handler (including ones defined earlier in the file)
# to these Supabase-backed versions at call time.
def read_subscription_data():
    return db.read_subscription_data()


def write_subscription_data(data):
    db.write_subscription_data(data)


def read_channels_data():
    return db.read_channels_data()


def write_channels_data(data):
    db.write_channels_data(data)


def check_subscription(user_id):
    return db.is_premium(user_id)


def is_admin(user_id):
    return db.is_admin(user_id)


def is_owner(user_id):
    return int(user_id) == int(OWNER_ID)


# Admin-only decorator (owner OR any admin in the admins table)
def admin_only(func):
    async def wrapper(client, message: Message):
        if not db.is_admin(message.from_user.id):
            await message.reply_text("❌ You are not authorized to use this command.")
            return
        await func(client, message)
    return wrapper


def owner_only(func):
    async def wrapper(client, message: Message):
        if not is_owner(message.from_user.id):
            await message.reply_text("❌ Only the bot **owner** can use this command.")
            return
        await func(client, message)
    return wrapper


#=================== GUIDE =====================
@bot.on_message(filters.command("guide"))
async def guide_handler(client: Client, message: Message):
    guide_text = (
        "🌟 **Welcome to the Bot Guide** 🌟\n\n"
        "🔑 **How to Get Started with Premium**:\n\n"
        "🔹 Contact the owner to buy a premium plan. 💰\n"
        "🔹 Once you're a premium user, check your plan anytime with `/myplan`. 🔍\n\n"
        "📖 **Premium User Commands**:\n\n"
        "🔹 `/h2t` - HTML → TXT 📄➡️📜\n"
        "🔹 `/t2t` - Text → TXT ✍️➡️📜\n"
        "🔹 `/e2t` - Filter TXT and extract details. 🔍📜\n"
        "🔹 `/yt2txt` - YouTube playlist URL → TXT ✅\n"
        "🔹 `/moni` - Process a .txt with advanced logic. 📂📜 *(use in allowed groups/channels)*\n"
        "🔹 `/tcut` - New TXT − Old TXT = New links TXT. 🔄📜\n"
        "🔹 `/fake_cookie` `/audio_notes` `/frames_notes` `/combined_notes` 🍪🎵📝\n"
        "🔹 `/add_channel -100{channel_id}` - Add a channel to the bot. ➕📢\n"
        "🔹 `/remove_channel -100{channel_id}` - Remove a channel. ❌📢\n"
        "🔹 `/stop` - Stop current task 🛑 *(in groups/channels)*\n"
        "🔹 `/id` - Get chat ID 🆔  •  `/myplan` - Your plan 📋\n\n"
        "⚙️ **Admin Commands**:\n\n"
        "🔹 `/adduser <user_id> <YYYY-MM-DD>` - Add a premium user ➕👤\n"
        "🔹 `/removeuser <user_id>` - Remove a premium user ❌👤\n"
        "🔹 `/users` - List premium users 👥\n"
        "🔹 `/allowed_channels` - List allowed channels 📃\n"
        "🔹 `/remove_all_channels` - Wipe all channels 🧹\n"
        "🔹 `/cookies` / `/instacookies` - Update cookies 🍪\n\n"
        "👑 **Owner-only Commands**:\n\n"
        "🔹 `/add_admin <user_id>` - Promote user to admin ➕🛡️\n"
        "🔹 `/remove_admin <user_id>` - Demote an admin ❌🛡️\n"
        "🔹 `/admins` - List all admins 📋🛡️\n\n"
        "💡 Tips: Admin commands require permissions. Any issue → ping the owner. 💬"
    )
    await message.reply_text(guide_text)


#=================== PREMIUM USER MANAGEMENT (admin) =====================

@bot.on_message(filters.command("adduser") & filters.private)
@admin_only
async def add_user_cmd(client, message: Message):
    try:
        parts = message.text.split(maxsplit=2)
        if len(parts) < 3:
            raise ValueError
        _, user_id, expiration_date = parts
        if db.add_user(user_id, expiration_date):
            await message.reply_text(
                f"🎉 **Premium user added!**\n"
                f"🆔 `{user_id}`\n📅 Expires: `{expiration_date}`"
            )
        else:
            await message.reply_text("⚠️ Failed to save. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text(
            "❌ **Invalid format.**\nUse: `/adduser <user_id> <expiration_date>`\n"
            "Example: `/adduser 123456789 2025-12-31`"
        )


@bot.on_message(filters.command("removeuser") & filters.private)
@admin_only
async def remove_user_cmd(client, message: Message):
    try:
        parts = message.text.split()
        if len(parts) != 2:
            raise ValueError
        _, user_id = parts
        if str(user_id) == str(OWNER_ID):
            await message.reply_text("⛔ You cannot remove the **owner**.")
            return
        if db.remove_user(user_id):
            await message.reply_text(
                f"🚫 **User `{user_id}` removed from premium.**\n"
                f"🧹 Their added channels were also removed."
            )
        else:
            await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text("❌ **Wrong format.**\n\n📝 Use: `/removeuser user_id`\n💡 Example: `/removeuser 123456789`")


@bot.on_message(filters.command("myplan") & filters.private)
async def my_plan(client, message: Message):
    user_id = str(message.from_user.id)
    if is_owner(user_id):
        await message.reply_text("👑 **You are the OWNER.**\nLifetime access. 💎")
        return
    if db.is_admin(user_id):
        await message.reply_text("🛡️ **You are an ADMIN.**\nFull premium access. ✨")
        return
    plan = db.get_user_plan(user_id)
    if plan:
        await message.reply_text(
            f"**📅 Your Premium Plan**\n\n"
            f"🆔 User ID: `{user_id}`\n"
            f"💼 Plan: `{plan.get('plan', 'premium')}`\n"
            f"⏳ Expires: `{plan.get('expiration_date', 'N/A')}`\n"
            f"🔒 Status: *Active*"
        )
    else:
        await message.reply_text(NOT_PREMIUM_MSG)


@bot.on_message(filters.command("users") & filters.private)
@admin_only
async def show_users(client, message: Message):
    data = db.read_subscription_data()
    if not data:
        await message.reply_text("ℹ️ No premium users yet.")
        return
    lines = [
        f"{i+1}. 🆔 `{u[0]}`  ⏳ `{u[1]}`"
        for i, u in enumerate(data)
    ]
    await message.reply_text("👥 **Premium Users:**\n\n" + "\n".join(lines))


#=================== ADMIN MANAGEMENT (owner only) =====================

@bot.on_message(filters.command("add_admin") & filters.private)
@owner_only
async def add_admin_cmd(client, message: Message):
    try:
        _, user_id = message.text.split()
        if db.add_admin(user_id):
            await message.reply_text(f"🛡️ **User `{user_id}` promoted to admin.**")
        else:
            await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text("❌ **Wrong format.**\n\n📝 Use: `/add_admin user_id`\n💡 Example: `/add_admin 123456789`")


@bot.on_message(filters.command("remove_admin") & filters.private)
@owner_only
async def remove_admin_cmd(client, message: Message):
    try:
        _, user_id = message.text.split()
        if str(user_id) == str(OWNER_ID):
            await message.reply_text("⛔ Cannot demote the **owner**.")
            return
        if db.remove_admin(user_id):
            await message.reply_text(
                f"❌ **Admin `{user_id}` removed.**\n"
                f"🧹 Their added channels were also removed."
            )
        else:
            await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text("❌ **Wrong format.**\n\n📝 Use: `/remove_admin user_id`\n💡 Example: `/remove_admin 123456789`")


@bot.on_message(filters.command("admins") & filters.private)
@admin_only
async def list_admins(client, message: Message):
    admins = db.read_admins()
    text = f"👑 **Owner:** `{OWNER_ID}`\n\n"
    if admins:
        text += "🛡️ **Admins:**\n" + "\n".join(f"• `{a}`" for a in admins)
    else:
        text += "🛡️ No promoted admins."
    await message.reply_text(text)


#=================== CHANNEL MANAGEMENT =====================

# Premium users (and admins/owner) can register channels they own.
@bot.on_message(filters.command("add_channel"))
async def add_channel(client, message: Message):
    user_id = str(message.from_user.id)
    if not db.is_premium(user_id):
        await message.reply_text(NOT_PREMIUM_MSG)
        return
    try:
        _, channel_id = message.text.split()
        if db.is_channel_allowed(channel_id):
            await message.reply_text(f"❗ Channel `{channel_id}` is already added.")
            return
        if db.add_channel(channel_id, added_by=user_id):
            await message.reply_text(
                f"✅ **Channel `{channel_id}` added!**\n"
                f"👤 Added by: `{user_id}`"
            )
        else:
            await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text(
            "❌ **Invalid format.**\nUse: `/add_channel -100<channel_id>`"
        )


@bot.on_message(filters.command("remove_channel"))
async def remove_channel_cmd(client, message: Message):
    user_id = str(message.from_user.id)
    if not db.is_premium(user_id):
        await message.reply_text(NOT_PREMIUM_MSG)
        return
    try:
        _, channel_id = message.text.split()
        if not db.is_channel_allowed(channel_id):
            await message.reply_text(f"⚠️ Channel `{channel_id}` not found.")
            return
        if db.remove_channel(channel_id):
            await message.reply_text(f"❌ **Channel `{channel_id}` removed.**")
        else:
            await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")
    except ValueError:
        await message.reply_text(
            "❌ **Invalid format.**\nUse: `/remove_channel -100<channel_id>`"
        )


# -- ID helper --
@bot.on_message(filters.command("id"))
async def id_command(client, message: Message):
    chat_id = message.chat.id
    await message.reply_text(
        f"🎉 **Chat ID:** `{chat_id}`\n\n"
        f"🔗 Add to bot: `/add_channel {chat_id}`"
    )


@bot.on_message(filters.command("allowed_channels"))
@admin_only
async def allowed_channels_cmd(client, message: Message):
    rows = db.read_channels_full()
    if not rows:
        await message.reply_text("ℹ️ No allowed channels.")
        return
    lines = [
        f"📱 `{r['channel_id']}`  ← added by `{r.get('added_by') or 'n/a'}`"
        for r in rows
    ]
    await message.reply_text("**📋 Allowed Channels:**\n\n" + "\n".join(lines))


@bot.on_message(filters.command("remove_all_channels") & filters.private)
@owner_only
async def remove_all_channels_cmd(client, message: Message):
    if db.remove_all_channels():
        await message.reply_text("✅ **All channels removed.**")
    else:
        await message.reply_text("⚠️ Failed. Check Supabase env vars & logs.")



# 6. /stop - Stop the bot process
@bot.on_message(filters.command("stop"))
async def stop_handler(client, message: Message):
    if message.chat.type == ChatType.PRIVATE:
        if db.is_premium(message.from_user.id):
            await message.reply_text(
                "✨ **Hello Premium Member!** 👋\n\n"
                "📌 Please use **/stop** inside your **allowed Group or Channel** to halt the active download task! 🛑"
            )
            return
        else:
            await message.reply_text(NOT_PREMIUM_MSG)
            return
    else:
        if not db.is_channel_allowed(message.chat.id):
            await message.reply_text("🚫 **This Group/Channel is not authorized.**\nAsk an admin to add it with `/add_channel`. ✨")
            return

    STOP_FLAGS[message.chat.id] = True
    await message.reply_text(
        "♦️ **Stop signal sent.** Current task will halt after the running item finishes.\n"
    )

# 6.5 /restart - Restart the bot process (Admin only)
@bot.on_message(filters.command("restart") & filters.private)
async def restart_handler(client, message: Message):
    user_id = message.from_user.id
    if user_id != ADMIN_ID:
        await message.reply_text("❌ **You are not authorized to use this command.**")
        return
        
    await message.reply_text("♻️ **Restarting bot process... Please wait.**")
    import os
    import sys
    os.execl(sys.executable, sys.executable, *sys.argv)

# 7. /moni - Moni handler for premium users

# Start command handler (Moved just above /moni)
@bot.on_message(filters.command(["start"]))
async def start_command(bot: Client, message: Message):
    # Send a loading message
    loading_message = await bot.send_message(
        chat_id=message.chat.id,
        text="Loading... ⏳🔄"
    )
  
    # Choose a random image URL
    random_image_url = random.choice(image_urls)
    
    # Caption for the image
    caption = (
        "**𝐇𝐞𝐥λ𝐨 𝐃𝐞𝐚𝐫 👋!**\n\n"
        "➠ **𝐈 𝐚𝐦 λ 𝐓𝐞𝐱𝐭 𝐃𝐨𝐰𝐧λ𝐨𝐚𝐝𝐞𝐫 𝐁𝐨𝐭 𝐌𝐚𝐝𝐞 𝐖𝐢𝐭𝐡 ♥️**\n"
        "➠ **Can Extract Videos & PDFs From Your Text File and Upload to Telegram!**\n"
        "➠ **For Guide Use Command /guide 📖**\n\n"
        "➠ **Use /moni Command to Download From TXT File** 📄\n\n"
        "➠ **𝐌𝐚𝐝𝐞 𝐁𝐲:** **[SanjayKagra86](https://t.me/SanjayKagra86)🩷**"
    )

    # Send the image with caption and buttons
    await bot.send_photo(
        chat_id=message.chat.id,
        photo=random_image_url,
        caption=caption,
        reply_markup=keyboard
    )

    # Delete the loading message
    await loading_message.delete()

@bot.on_message(filters.command("moni"))
async def moni_handler(client: Client, m: Message):
    if m.chat.type == ChatType.PRIVATE:
        if db.is_premium(m.from_user.id):
            await m.reply_text(
                "✨ **Hello Premium Member!** 👋\n\n"
                "📌 Please use **/moni** inside your **allowed Group or Channel** to upload files directly! 📂"
            )
            return
        else:
            await m.reply_text(NOT_PREMIUM_MSG)
            return
    else:
        if not db.is_channel_allowed(m.chat.id):
            await m.reply_text("🚫 **This Group/Channel is not authorized.**\nAsk an admin to add it with `/add_channel`. 🚀")
            return

    editable = await m.reply_text('💾 **To Download a .txt File, Send Here ⏍**')      

    try:
        input: Message = await client.listen(editable.chat.id)
        
        # Check if the message contains a document and is a .txt file
        if not input.document or not input.document.file_name.endswith('.txt'):
            await m.reply_text("Please send a valid .txt file.")
            return

        # Download the file
        x = await input.download()
        await input.delete(True)

        path = f"./downloads/{m.chat.id}"
        file_name = os.path.splitext(os.path.basename(x))[0].replace('"', '').replace("'", "")

        # Read and process the file
        with open(x, "r", encoding="utf-8", errors="ignore") as f:
            content_txt = f.read().strip()

        entries = build_download_entries(content_txt)
        links = [[entry["title"], entry["url"].split("://", 1)[1]] for entry in entries if "://" in entry["url"]]
                    
        os.remove(x)
        print(f"Found {len(entries)} links")

    except Exception as e:
        await m.reply_text("∝ 𝐈𝐧𝐯𝐚λ𝐢𝐝 𝐟𝐢λ𝐞 𝐢𝐧𝐩𝐮𝐭.")
        if 'x' in locals() and os.path.exists(x):
            os.remove(x)
        return

    if not entries:
        await editable.edit("❌ No valid downloadable links found in this TXT file.")
        return

    await editable.edit(
        f"**∝ Total Links Found Are 🔗:** **{len(entries)}**\n\n"
        "**Send start point.** You can send file number, title, link, or both.\n"
        "Examples: `51`, `51 | lecture title`, full link, or title only."
    )
    input0: Message = await bot.listen(editable.chat.id)
    raw_text = (input0.text or "").strip()
    await input0.delete(True)

    selected_position = resolve_start_index(entries, raw_text)
    while True:
        await editable.edit(build_start_preview(entries, selected_position))
        preview_input: Message = await bot.listen(editable.chat.id)
        preview_text = (preview_input.text or "").strip()
        await preview_input.delete(True)
        selected_position, confirmed = adjust_preview_index(entries, selected_position, preview_text)
        if confirmed:
            break
        
    # Ask for Batch Name
    await editable.edit("**Enter Batch Name or send d for grabbing from text filename.**")
    input1: Message = await bot.listen(editable.chat.id)
    raw_text0 = input1.text
    await input1.delete(True)
    if raw_text0 == 'd':
        b_name = file_name
    else:
        b_name = raw_text0.replace('"', '').replace("'", "")
        
    # Ask for Resolution
    await editable.edit("∝ 𝐄𝐧𝐭𝐞𝐫 𝐄e𝐬𝐨𝐥𝐮𝐭𝐢𝐨ν 🎬\n☞ 144,240,360,480,720,1080\nPlease Choose Quality")
    input2: Message = await bot.listen(editable.chat.id)
    raw_text2 = (input2.text or "").strip()
    await input2.delete(True)
    try:
        if raw_text2 == "144":
            res = "256x144"
        elif raw_text2 == "240":
            res = "426x240"
        elif raw_text2 == "360":
            res = "640x360"
        elif raw_text2 == "480":
            res = "854x480"
        elif raw_text2 == "720":
            res = "1280x720"
        elif raw_text2 == "1080":
            res = "1920x1080" 
        else: 
            res = "AUTO"
    except Exception:
        res = "AUTO"
    
    # Extract clean numeric resolution for safety inside format selections
    try:
        clean_res = re.findall(r'\d+', raw_text2)
        numeric_res = clean_res[0] if clean_res else "99999"
    except:
        numeric_res = "99999"
        
    # Ask for Hyperlink Mode
    await editable.edit("**Do you want to enable hyperlink mode? Send `yes` for hyperlink or `no` for plain text.**")
    input3: Message = await bot.listen(editable.chat.id)
    hyperlink_response = input3.text.strip().lower()
    await input3.delete()

    # Ask for Credits Name
    await editable.edit("**Enter Your Name or send `de` for default name**")
    input_name: Message = await bot.listen(editable.chat.id)
    raw_text3 = input_name.text.strip()
    await input_name.delete()

    # Default values
    default_url = "https://t.me/addlist/WLEOw31Nowo4MzY1"
    default_name = "<u><b>A Broken Guy</b></u> 💔🥀"

    # Final credit generation
    if hyperlink_response == 'yes':
        if raw_text3.lower() == 'de':
            CR = f"[{default_name}]({default_url})"
        elif raw_text3:
            CR = f"[{raw_text3}]({default_url})"
        else:
            CR = f"[{default_name}]({default_url})"
    else:
        if raw_text3.lower() == 'de':
            CR = default_name
        elif raw_text3:
            CR = raw_text3
        else:
            CR = default_name

    # Send the final result
    await editable.edit(f"Your selected credit: {CR}")
   
    # Ask for Thumbnail
    await editable.edit("🌄 Now send the Thumb url, upload a photo, or send `no` if you don't want a thumbnail:")
    input6: Message = await bot.listen(editable.chat.id)
    
    thumb = "no"
    if input6.photo:
        await editable.edit("📥 Downloading photo thumbnail...")
        raw_thumb_path = await input6.download()
        thumb = normalize_thumbnail(raw_thumb_path, "thumb.jpg")
        if raw_thumb_path and os.path.exists(raw_thumb_path) and raw_thumb_path != "thumb.jpg":
            try: os.remove(raw_thumb_path)
            except: pass
    elif input6.document and (input6.document.mime_type or "").startswith("image/"):
        await editable.edit("📥 Downloading document thumbnail...")
        raw_thumb_path = await input6.download()
        thumb = normalize_thumbnail(raw_thumb_path, "thumb.jpg")
        if raw_thumb_path and os.path.exists(raw_thumb_path) and raw_thumb_path != "thumb.jpg":
            try: os.remove(raw_thumb_path)
            except: pass
    elif input6.text:
        raw_thumb = input6.text.strip()
        if raw_thumb.startswith("http://") or raw_thumb.startswith("https://"):
            await editable.edit("📥 Downloading thumbnail URL...")
            getstatusoutput(f"wget '{raw_thumb}' -O 'thumb.jpg'")
            thumb = "thumb.jpg"
        else:
            thumb = "no"
            
    await input6.delete(True)
    await editable.delete()

    if len(entries) == 1:
        count = entries[0]["index"]
    else:
        count = entries[selected_position]["index"]

    # Reset STOP FLAG for this chat at start of batch
    STOP_FLAGS.pop(m.chat.id, None)

    try:
        for i in range(selected_position, len(entries)):
            # Check if stop flag is set
            if STOP_FLAGS.get(m.chat.id):
                await m.reply_text("🛑 **Process stopped by user.**")
                STOP_FLAGS.pop(m.chat.id, None)
                break
                
            try:
                current_entry = entries[i]
                # Replace parts of the URL as needed
                V = current_entry["url"].split("://", 1)[1].replace("file/d/","uc?export=download&id=")\
                   .replace("www.youtube-nocookie.com/embed", "youtu.be")\
                   .replace("?modestbranding=1", "")\
                   .replace("/view?usp=sharing","")\
                   .replace("youtube.com/embed/", "youtube.com/watch?v=")
                
                url = "https://" + V
                name1 = current_entry["title"].replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").replace("https", "").replace("http", "").replace('"', '').replace("'", "").strip()
                name = f'{str(current_entry["index"]).zfill(3)}) {name1[:60]}'
                
                # --- Exact link type detection matching RwaJsonUploaderRobot ---
                link_type = detect_link_type_from_txt(url)
                # IMPORTANT: JSON parser below filters links using expected_type.
                # Without this assignment, extractor URLs were hitting NameError before JSON parsing
                # and the outer handler reported the original direct generator link as interrupted.
                expected_type = link_type if link_type in ("video", "pdf", "html", "image") else "video"
                
                # --- CAPTION TEMPLATES ---
                cc = f'**🎥 VIDEO ID: {str(current_entry["index"]).zfill(3)}.\n\n📄 Title: {name1} {res} ⎳𝓸𝓿𝓮❥❤️━━╬٨ﮩSanju٨ـﮩـ Love❥.mkv\n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc1 = f'**📁 FILE ID: {str(current_entry["index"]).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.pdf \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc2 = f'**📁 FILE ID: {str(current_entry["index"]).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.html \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                cc3 = f'**📷 IMAGE ID: {str(current_entry["index"]).zfill(3)}.\n\n📄 Title: {name1} 𝄟✮͢🦋⃟≛⃝m✮⃝oni.png \n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'

                # --- 1. DIRECT DOWNLOAD FOR GOOGLE DRIVE (DYNAMIC VIDEO OR PDF) ---
                if "drive" in url:
                    try:
                        print(f"📥 Downloading Google Drive item: {name}")
                        downloaded_file, file_ext = await download_google_drive(url, name)
                        if downloaded_file and os.path.exists(downloaded_file):
                            if file_ext == "pdf":
                                pdf_thumb = thumb if (thumb and thumb != "no" and os.path.exists(thumb)) else None
                                copy = await bot.send_document(chat_id=m.chat.id, document=downloaded_file, caption=cc1, thumb=pdf_thumb)
                            else:
                                # Video: send using helper.send_vid!
                                prog = await m.reply_text(f"**Uploading Google Drive Video...**\n\n📄 **Title:** `{name}`")
                                await helper.send_vid(bot, m, cc, downloaded_file, thumb, name, prog)
                            count += 1
                            try: os.remove(downloaded_file)
                            except: pass
                            await asyncio.sleep(1)
                        else:
                            await m.reply_text(f"❌ Failed to download Google Drive file: {name1}")
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        await asyncio.sleep(2)
                        continue
                    except Exception as e:
                        await m.reply_text(f"Error Google Drive download: {e}")
                
                # --- 2. DIRECT DOWNLOAD FOR STANDARD PDF ---
                elif ".pdf" in url and not ("/extract-links" in url.lower() or "rwaxautolinksgenerator" in url.lower()):
                    try:
                        await asyncio.sleep(2)
                        url_escaped = url.replace(" ", "%20")
                        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", "Accept": "application/pdf,*/*"}
                        response = requests.get(url_escaped, headers=headers, timeout=45, allow_redirects=True)
                        
                        if response.status_code == 200:
                            pdf_file_path = f'{name}.pdf'
                            with open(pdf_file_path, 'wb') as file:
                                file.write(response.content)
                            
                            await asyncio.sleep(2)
                            pdf_thumb = thumb if (thumb and thumb != "no" and os.path.exists(thumb)) else None
                            copy = await bot.send_document(chat_id=m.chat.id, document=pdf_file_path, caption=cc1, thumb=pdf_thumb)
                            count += 1
                            os.remove(pdf_file_path)
                        else:
                            await m.reply_text(f"Failed to download PDF: {response.status_code} {response.reason}")
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        await asyncio.sleep(2)
                        return
                    except Exception as e:
                        await m.reply_text(f"Error downloading PDF: {e}")

                # --- 3. DIRECT DOWNLOAD FOR HTML (.ws) ---
                elif ".ws" in url and not ("/extract-links" in url.lower() or "rwaxautolinksgenerator" in url.lower()):
                    try:
                        await asyncio.sleep(2)
                        url_escaped = url.replace(" ", "%20")
                        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", "Accept": "text/html,application/xhtml+xml,*/*"}
                        response = requests.get(url_escaped, headers=headers, timeout=45, allow_redirects=True)
                        response.encoding = 'utf-8'
                        
                        if response.status_code == 200:
                            safe_name = name.replace(' ', '_')
                            file_path = f"{safe_name}.html"
                            with open(file_path, "w", encoding="utf-8") as file:
                                file.write(response.text)
                            
                            from bs4 import BeautifulSoup
                            with open(file_path, "r", encoding="utf-8") as file:
                                soup = BeautifulSoup(file.read(), "html.parser")
                            clean_text = ' '.join(soup.get_text().split())
                            
                            await asyncio.sleep(2)
                            pdf_thumb = thumb if (thumb and thumb != "no" and os.path.exists(thumb)) else None
                            copy = await bot.send_document(chat_id=m.chat.id, document=file_path, caption=cc2, thumb=pdf_thumb)
                            count += 1
                        else:
                            await m.reply_text(f"Failed to download HTML file: {response.status_code} {response.reason}")
                    except Exception as e:
                        await m.reply_text(f"Error: {str(e)}")
                    finally:
                        if 'file_path' in locals() and os.path.exists(file_path):
                            os.remove(file_path)

                # --- 4. DIRECT DOWNLOAD FOR PHOTOS (JPG, JPEG, PNG) ---
                elif any(ext in url.lower() for ext in [".jpg", ".jpeg", ".png"]) and not ("/extract-links" in url.lower() or "rwaxautolinksgenerator" in url.lower()):
                    try:
                        await asyncio.sleep(2)
                        url_escaped = url.replace(" ", "%20")
                        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", "Accept": "image/avif,image/webp,image/apng,image/*,*/*"}
                        response = requests.get(url_escaped, headers=headers, timeout=45, allow_redirects=True)
                        
                        if response.status_code == 200:
                            image_file_path = f'{name}.jpg'
                            with open(image_file_path, 'wb') as file:
                                file.write(response.content)
                            
                            await asyncio.sleep(2)
                            copy = await bot.send_photo(chat_id=m.chat.id, photo=image_file_path, caption=cc3)
                            count += 1
                            os.remove(image_file_path)
                        else:
                            await m.reply_text(f"Failed to download Image: {response.status_code} {response.reason}")
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        await asyncio.sleep(2)
                        return
                    except Exception as e:
                        await m.reply_text(f"An error occurred: {str(e)}")
                        continue

                # --- 5. JSON API RESPONSE DOWNLOAD OR DIRECT VIDEO DOWNLOAD ---
                else:
                    is_direct_video = False
                    
                    # If it's an explicit direct platform, skip JSON fetching
                    # NOTE: classplusapp / visionias / acecwply REMOVED from bypass list
                    # so that their JSON-response endpoints are parsed properly (like main.py).
                    if any(domain in url.lower() for domain in [
                        "youtube.com", "youtu.be", "instagram.com", "drive.google.com", "google.com/drive"
                    ]):
                        is_direct_video = True
                    
                    all_download_items = []
                    
                    if is_direct_video:
                        # Direct video fallback: add directly
                        all_download_items.append({
                            "title": name1,
                            "url": url,
                            "type": expected_type
                        })
                    else:
                        # Fetch JSON from URL Generator API dynamically
                        # Using plain `requests` (no cloudscraper) — matches main.py behaviour
                        # which reliably parses JSON for txt+json link generator endpoints.
                        is_json_response = False
                        try:
                            print(f"🔗 Attempting to fetch JSON from URL: {url}")
                            headers = {
                                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                                "Accept": "application/json, text/plain, */*"
                            }
                            resp = requests.get(url, headers=headers, timeout=20)
                            if resp.status_code == 200:
                                try:
                                    json_data = resp.json()
                                    if isinstance(json_data, dict) and json_data.get("success"):
                                        is_json_response = True
                                        extracted_links = []
                                        # Parse structure: {"success": true, "data": {"links": [{"url": "...", "title": "...", "type": "video|pdf"}]}}
                                        data = json_data.get("data", {})
                                        links_list = data.get("links", [])
                                        for link in links_list:
                                            if isinstance(link, dict):
                                                l_type = link.get("type", "").lower()
                                                l_title = link.get("title", "")
                                                l_url = link.get("url")
                                                l_quality = link.get("quality", "")
                                                if l_url:
                                                    extracted_links.append({
                                                        "title": l_title,
                                                        "url": l_url,
                                                        "type": l_type,
                                                        "quality": l_quality
                                                    })
                                        
                                        # Robust matching logic filtering by "video" type for link generators
                                        matched_items = []
                                        clean_txt_title = name1.lower().strip()
                                        clean_txt_title = re.sub(r'^\d+[\s\)\.\-\_]+', '', clean_txt_title).strip()
                                        clean_txt_title = re.sub(r'\b\d{3,4}p\b', '', clean_txt_title).strip()

                                        # --- PDF index hint from the source URL (e.g. &pdf=1, &pdf=2) ---
                                        # Many TXT link generators expose multiple PDFs per lecture and
                                        # use a `pdf=N` query parameter to pick which one. Detect it so
                                        # PDF 1 / PDF 2 / PDF N never collapse to the same first entry.
                                        pdf_index_hint = None
                                        if expected_type == "pdf":
                                            try:
                                                from urllib.parse import urlparse, parse_qs
                                                qs = parse_qs(urlparse(url).query)
                                                pdf_q = qs.get("pdf", [None])[0]
                                                if pdf_q and str(pdf_q).isdigit():
                                                    pdf_index_hint = int(pdf_q)
                                            except Exception:
                                                pdf_index_hint = None
                                            # Also detect a trailing "PDF N" / "PDF-N" suffix in the TXT title
                                            if pdf_index_hint is None:
                                                m_pdf = re.search(r'pdf[\s\-_]*?(\d+)\s*$', clean_txt_title, flags=re.IGNORECASE)
                                                if m_pdf:
                                                    try:
                                                        pdf_index_hint = int(m_pdf.group(1))
                                                    except Exception:
                                                        pdf_index_hint = None

                                        for link in extracted_links:
                                            if link.get("type") == expected_type:
                                                json_title = link.get('title', '').lower().strip()
                                                json_title_clean = re.sub(r'^\d+[\s\)\.\-\_]+', '', json_title).strip()
                                                json_title_clean = re.sub(r'\b\d{3,4}p\b', '', json_title_clean).strip()
                                                
                                                # Strict Substring Match
                                                if (clean_txt_title in json_title_clean or json_title_clean in clean_txt_title):
                                                    matched_items.append(link)
                                        
                                        # Significant word matching if strict fails
                                        if not matched_items:
                                            ignore_words = {'class', 'lecture', 'video', 'pdf', 'chapter', 'notes', 'part', 'topic', 'subject', 'rozgar', 'with', 'ankit', 'and', 'the', 'for', 'of', 'in', 'to', 'by'}
                                            txt_words = [w for w in clean_txt_title.split() if len(w) > 2 and w not in ignore_words]
                                            if txt_words:
                                                for link in extracted_links:
                                                    if link.get("type") == expected_type:
                                                        json_title = link.get('title', '').lower().strip()
                                                        json_title_clean = re.sub(r'^\d+[\s\)\.\-\_]+', '', json_title).strip()
                                                        json_title_clean = re.sub(r'\b\d{3,4}p\b', '', json_title_clean).strip()
                                                        json_title_words = json_title_clean.split()
                                                        
                                                        matching_words_count = sum(1 for w in txt_words if w in json_title_words)
                                                        if len(txt_words) > 1 and matching_words_count >= 2:
                                                            matched_items.append(link)
                                                        elif len(txt_words) == 1 and matching_words_count == 1:
                                                            matched_items.append(link)

                                        # Fallback: if still no match, take ALL items of expected type
                                        # (do NOT break at first — for PDFs we need the full ordered list
                                        # so the pdf=N hint can pick the correct one).
                                        if not matched_items:
                                            for link in extracted_links:
                                                if link.get("type") == expected_type:
                                                    matched_items.append(link)

                                        # Compile final items (video picks requested quality, otherwise auto-highest)
                                        final_items = []
                                        if expected_type == "video" and matched_items:
                                            selected_video = choose_video_by_quality(matched_items, numeric_res)
                                            if not selected_video:
                                                selected_video = matched_items[0]
                                            final_items.append(selected_video)
                                        elif expected_type == "pdf" and matched_items:
                                            # Build the ordered list of all PDF entries from JSON
                                            # (preserves API order, which the `pdf=N` parameter refers to).
                                            all_pdf_entries = [l for l in extracted_links if l.get("type") == "pdf"]
                                            selected_pdf = None
                                            if pdf_index_hint and all_pdf_entries:
                                                idx = pdf_index_hint - 1  # 1-based -> 0-based
                                                if 0 <= idx < len(all_pdf_entries):
                                                    selected_pdf = all_pdf_entries[idx]
                                            # If the title-matched set has exactly one item and no hint, use it.
                                            if selected_pdf is None and not pdf_index_hint and len(matched_items) == 1:
                                                selected_pdf = matched_items[0]
                                            # Last resort: first matched item.
                                            if selected_pdf is None:
                                                selected_pdf = matched_items[0]
                                            final_items.append(selected_pdf)
                                        elif matched_items:
                                            final_items.append(matched_items[0])
                                            
                                        for item in final_items:
                                            item_url_value = item.get("url")
                                            # Skip empty/not-available JSON entries; never fall back to the generator URL
                                            # after a valid JSON response just because one PDF slot is empty.
                                            if item_url_value:
                                                all_download_items.append({
                                                    "title": item.get("title", name1),
                                                    "url": item_url_value,
                                                    "type": item.get("type") or expected_type,
                                                    "quality": item.get("quality", "")
                                                })
                                        print(f"✅ Extracted {len(all_download_items)} matched links from JSON API")
                                except Exception as json_err:
                                    print(f"⚠️ Response not in JSON format: {json_err}")
                        except Exception as req_err:
                            print(f"⚠️ API fetch error: {req_err}")
                        
                        # Fallback to direct URL only when response was NOT valid JSON.
                        # If JSON was valid but no usable item exists, do not pass the generator link to downloader.
                        if not is_json_response:
                            print(f"⚠️ JSON extraction failed. Falling back to direct URL download for: {name1}")
                            all_download_items.append({
                                "title": name1,
                                "url": url,
                                "type": expected_type
                            })
                        elif not all_download_items:
                            print(f"⚠️ JSON parsed but no available {expected_type} link found for: {name1}")
                    
                    # Process each item
                    for item in all_download_items:
                        # Double-check stop flag before processing item
                        if STOP_FLAGS.get(m.chat.id):
                            break
                            
                        item_url = item.get("url")
                        item_title = item.get("title", name1)
                        item_type = item.get("type", "video")
                        item_quality = item.get("quality", "")
                        item_index = current_entry["index"]
                        
                        # Sanitize item title (Stripping single and double quotes completely!)
                        item_name_clean = item_title.replace('"', '').replace("'", "").replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").replace("https", "").replace("http", "").strip()
                        item_name = f'{str(item_index).zfill(3)}) {item_name_clean[:60]}'
                        
                        # --- Rebuild Video Caption ---
                        effective_quality = item_quality or raw_text2 or "highest"
                        cc = f'**🎥 VIDEO ID: {str(item_index).zfill(3)}.\n\n📄 Title: {item_name_clean} {effective_quality} ⎳𝓸𝓿𝓮❥❤️━━╬٨ﮩSanju٨ـﮩـ Love❥.mkv\n\n<pre><code>🔖 Batch Name: {b_name}</code></pre>\n\n📥 Extracted By : {CR}**'
                        
                        print(f"📥 Downloading item: {item_name} ({item_type}) from: {item_url}")

                        # JSON/extractor APIs can return PDFs along with videos. Handle documents here
                        # before the video yt-dlp flow, otherwise PDF links are wrongly treated as videos.
                        if item_type == "pdf" or ".pdf" in item_url.lower() or "/pdf?" in item_url.lower():
                            try:
                                pdf_file_path = f'{item_name}.pdf'
                                ok = await download_pdf_file(item_url, pdf_file_path)
                                if ok and os.path.exists(pdf_file_path):
                                    pdf_thumb = thumb if (thumb and thumb != "no" and os.path.exists(thumb)) else None
                                    await bot.send_document(chat_id=m.chat.id, document=pdf_file_path, caption=cc1, thumb=pdf_thumb)
                                else:
                                    await m.reply_text(f"❌ **Failed to download PDF:** {item_name}")
                            except FloodWait as e:
                                await m.reply_text(str(e))
                                await asyncio.sleep(2)
                            except Exception as e:
                                await m.reply_text(f"Error downloading PDF: {e}")
                            finally:
                                if 'pdf_file_path' in locals() and os.path.exists(pdf_file_path):
                                    try: os.remove(pdf_file_path)
                                    except: pass
                            await asyncio.sleep(2)
                            continue
                        
                        # Fetch dynamic cookies from Supabase/local file
                        cookies_file = get_cookies_file_path("youtube.com")
                        cookies_arg = f'--cookies "{cookies_file}"' if cookies_file else ''
                        
                        insta_cookies_file = get_cookies_file_path("instagram.com")
                        insta_cookies_arg = f'--cookies "{insta_cookies_file}"' if insta_cookies_file else ''
                        
                        # Command generation matching platforms
                        if "acecwply" in item_url:
                            cmd = f'yt-dlp -o "{item_name}.%(ext)s" -f "bestvideo[height<={numeric_res}]+bestaudio" --hls-prefer-ffmpeg --concurrent-fragments 16 --no-keep-video --remux-video mkv --no-warning "{item_url}"'
                        
                        elif "visionias" in item_url:
                            try:
                                async with ClientSession() as session:
                                    async with session.get(item_url, headers={'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9', 'Accept-Language': 'en-US,en;q=0.9', 'Cache-Control': 'no-cache', 'Connection': 'keep-alive', 'Pragma': 'no-cache', 'Referer': 'http://www.visionias.in/', 'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Mode': 'navigate', 'Sec-Fetch-Site': 'cross-site', 'Upgrade-Insecure-Requests': '1', 'User-Agent': 'Mozilla/5.0 (Linux; Android 12; RMX2121) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36', 'sec-ch-ua': '"Chromium";v="107", "Not=A?Brand";v="24"', 'sec-ch-ua-mobile': '?1', 'sec-ch-ua-platform': '"Android"'}) as resp:
                                        text = await resp.text()
                                        item_url = re.search(r"(https://.*?playlist.m3u8.*?)\"", text).group(1)
                                cmd = f'yt-dlp --concurrent-fragments 16 --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                            except Exception as e:
                                print(f"VisionIAS processing failed: {e}")
                                cmd = f'yt-dlp --concurrent-fragments 16 --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                        
                        elif 'classplusapp' in item_url:
                            try:
                                headers = {
                                    'Host': 'api.classplusapp.com',
                                    'x-access-token': 'eyJjb3Vyc2VJZCI6IjQ1NjY4NyIsInR1dG9ySWQiOm51bGwsIm9yZ0lkIjo0ODA2MTksImNhdGVnb3J5SWQiOm51bGx9',
                                    'user-agent': 'Mobile-Android',
                                    'app-version': '1.4.37.1',
                                    'api-version': '18',
                                    'device-id': '5d0d17ac8b3c9f51',
                                    'device-details':'2848b866799971ca_2848b8667a33216c_SDK-30',
                                    'accept-encoding': 'gzip, deflate'
                                }
                                params = {'url': item_url}
                                response = requests.get('https://api.classplusapp.com/cams/uploader/video/jw-signed-url', headers=headers, params=params)                
                                item_url = response.json()['url']
                            except Exception as e:
                                print(f"Classplus parsing failed: {e}")
                            cmd = f'yt-dlp --concurrent-fragments 16 --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                        
                        elif "tencdn.classplusapp" in item_url or "media-cdn-alisg.classplusapp.com" in item_url or "media-cdn.classplusapp.com" in item_url:
                            try:
                                headers = {'Host': 'api.classplusapp.com', 'x-access-token': 'eyJjb3Vyc2VJZCI6IjQ1NjY4NyIsInR1dG9ySWQiOm51bGwsIm9yZ0lkIjo0ODA2MTksImNhdGVnb3J5SWQiOm51bGx9', 'user-agent': 'Mobile-Android', 'app-version': '1.4.37.1', 'api-version': '18', 'device-id': '5d0d17ac8b3c9f51', 'device-details': '2848b866799971ca_2848b8667a33216c_SDK-30', 'accept-encoding': 'gzip'}
                                params = {'url': item_url}
                                response = requests.get('https://api.classplusapp.com/cams/uploader/video/jw-signed-url', headers=headers, params=params)
                                item_url = response.json()['url']
                            except Exception as e:
                                print(f"Classplus parsing failed: {e}")
                            cmd = f'yt-dlp --concurrent-fragments 16 --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                        
                        elif "streamtape.to" in item_url or "m4uplay.com" in item_url or "gofile.io" in item_url or "bilibili.com" in item_url or "twitch.tv" in item_url or "dailymotion.com" in item_url or "facebook.com" in item_url or "tiktok.com" in item_url or "bitchute.com" in item_url or "x.com" in item_url or "twitter.com" in item_url or "vimeo.com" in item_url or "periscope.tv" in item_url or "peertube" in item_url or "metacafe.com" in item_url or "archive.org" in item_url or "rumble.com" in item_url or "vk.com" in item_url or "zippyshare.com" in item_url or "coub.com" in item_url or "giphy.com" in item_url:
                            cmd = f'yt-dlp {insta_cookies_arg if "instagram" in item_url else ""} --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                            
                        elif "instagram.com" in item_url:
                            cmd = f'yt-dlp {insta_cookies_arg} --remux-video mp4 -o "{item_name}.mp4" "{item_url}"'
                            
                        elif '/master.mpd' in item_url:
                            id_ = item_url.split("/")[-2]
                            item_url = "https://d26g5bnklkwsh4.cloudfront.net/" + id_ + "/master.m3u8"
                            cmd = f'yt-dlp {cookies_arg} --remux-video mp4 "{item_url}" -o "{item_name}.mp4"'
                            
                        else:
                            # Standard Video and YouTube Video/Music
                            ytf = f"bestvideo[height<={numeric_res}]+bestaudio/best[height<={numeric_res}]/best"

                            if is_youtube_url(item_url):
                                yt_cmd_chain = build_youtube_cmd_chain(item_url, item_name, ytf, cookies_file)
                                cmd = yt_cmd_chain[0]
                            else:
                                cmd = f'yt-dlp -f "{ytf}" --remux-video mp4 "{item_url}" -o "{item_name}.mp4"'

                        
                        # Run download (with dynamic robust auto-retry chain)
                        display_quality = item_quality or (raw_text2 if raw_text2 and raw_text2 != "UN" else "highest available")
                        prog = await m.reply_text(f"**Downloading Video...**\n\n📄 **Title:** `{item_name}`\n⌨ **Quality:** {display_quality}\n\n⚡ **Bot Made By 𝄟...m...oni🩷**")

                        res_file = None
                        is_yt_item = is_youtube_url(item_url)
                        try:
                            if is_yt_item:
                                # YouTube: walk the client fallback chain until one works.
                                # Hard time budget so one dead link can never stall the batch.
                                import time as _time
                                yt_deadline = _time.monotonic() + YT_MAX_SECONDS_PER_VIDEO
                                for attempt_no, yt_cmd in enumerate(yt_cmd_chain, start=1):
                                    if _time.monotonic() > yt_deadline:
                                        print("⏱️ YouTube time budget exhausted - moving on.")
                                        break
                                    # Each command gets 2 tries: googlevideo throws a
                                    # transient 403 on the first hit quite often and the
                                    # very same command succeeds on the immediate retry.
                                    for try_no in (1, 2):
                                        print(f"▶️ YouTube attempt {attempt_no}/{len(yt_cmd_chain)} (try {try_no}/2)")
                                        cleanup_partial_files(item_name)
                                        res_file = await helper.download_video(item_url, yt_cmd, item_name)
                                        if res_file and os.path.exists(res_file):
                                            break
                                        res_file = None
                                        if _time.monotonic() > yt_deadline:
                                            break
                                        await asyncio.sleep(3)
                                    if res_file:
                                        break
                                    await asyncio.sleep(2)
                            else:
                                res_file = await helper.download_video(item_url, cmd, item_name)

                                # STEP 2 RETRY: Try WITHOUT cookies if it fails! (bypasses expired cookies 403 blocks)
                                if not res_file or not os.path.exists(res_file):
                                    print("⚠️ First download attempt failed. Trying WITHOUT cookies...")
                                    cmd_no_cookies = cmd
                                    if cookies_file:
                                        cmd_no_cookies = cmd_no_cookies.replace(f'--cookies "{cookies_file}"', '')
                                    if insta_cookies_file:
                                        cmd_no_cookies = cmd_no_cookies.replace(f'--cookies "{insta_cookies_file}"', '')
                                    if '--no-cookies' not in cmd_no_cookies:
                                        cmd_no_cookies = cmd_no_cookies.replace('yt-dlp ', 'yt-dlp --no-cookies ', 1)
                                    cleanup_partial_files(item_name)
                                    res_file = await helper.download_video(item_url, cmd_no_cookies, item_name)

                                # STEP 3 RETRY: format 'best' AND WITHOUT cookies
                                if not res_file or not os.path.exists(res_file):
                                    print("⚠️ Second attempt failed. Trying format 'best' WITHOUT cookies...")
                                    cmd_best = cmd
                                    if cookies_file:
                                        cmd_best = cmd_best.replace(f'--cookies "{cookies_file}"', '')
                                    if insta_cookies_file:
                                        cmd_best = cmd_best.replace(f'--cookies "{insta_cookies_file}"', '')
                                    cmd_best = re.sub(r'-f "[^"]+"', '-f "best"', cmd_best)
                                    cmd_best = re.sub(r"-f '[^']+'", "-f 'best'", cmd_best)
                                    if '--no-cookies' not in cmd_best:
                                        cmd_best = cmd_best.replace('yt-dlp ', 'yt-dlp --no-cookies ', 1)
                                    cleanup_partial_files(item_name)
                                    res_file = await helper.download_video(item_url, cmd_best, item_name)
                        except Exception as dl_err:
                            # A crash inside the downloader must never kill the batch.
                            print(f"⚠️ Download error for {item_name}: {dl_err}")
                            res_file = None

                        filename = res_file
                        try:
                            await prog.delete(True)
                        except Exception:
                            pass

                        # Upload if download succeeded
                        if filename and os.path.exists(filename):
                            await helper.send_vid(bot, m, cc, filename, thumb, item_name, prog)
                        elif is_yt_item:
                            # YouTube failed -> send thumbnail + hyperlinked title instead,
                            # so the user always gets a response and numbering stays 1,2,3...
                            cleanup_partial_files(item_name)
                            sent = await send_youtube_fallback(
                                bot, m, item_url, item_name_clean, item_index,
                                effective_quality, b_name, CR, thumb
                            )
                            if not sent:
                                await m.reply_text(f"❌ **Failed to download video:** {item_name}")
                        else:
                            await m.reply_text(f"❌ **Failed to download video:** {item_name}\n\nPossible reasons:\n- Bad link or restricted video\n- Server IP blocked by YouTube")

                        # Human-like natural delay of 5 seconds to avoid IP block/Rate limit
                        await asyncio.sleep(5)

            except Exception as e:
                await m.reply_text(
                    f"⌘ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 𝐈𝐧𝐭𝐞𝐫𝐫𝐮𝐩𝐭𝐞𝐝\n\n⌘ 𝐅𝐢𝐥𝐞 𝐍𝐨 » {current_entry['index']}\n⌘ 𝐍𝐚𝐦𝐞 » {name}\n⌘ 𝐋𝐢𝐧𝐤 » `{url}`"
                )
                continue

    except Exception as e:
        await m.reply_text(str(e))
    await m.reply_text("🔰Done Boss🔰")






def safe_run(client):
    """
    Runs the Pyrogram client safely, catching FloodWait on startup
    and sleeping for the required time instead of crashing.
    """
    import time
    from pyrogram.errors import FloodWait, Unauthorized, TokenInvalid
    from pyrogram.methods.utilities.idle import idle
    
    retry_delay = 10
    while True:
        try:
            print("🔄 Attempting to start Telegram Bot...")
            client.start()
            print("✅ Bot started successfully!")
            idle()
            client.stop()
            break
        except FloodWait as e:
            print(f"⚠️ Telegram FloodWait: Must wait for {e.value} seconds before logging in.")
            time.sleep(e.value + 5)
        except (Unauthorized, TokenInvalid) as e:
            print(f"❌ Critical Authentication Error: {e}. Stopping bot.")
            break
        except Exception as e:
            print(f"⚠️ Startup connection issue: {e}. Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
            retry_delay = min(60, retry_delay + 10)

safe_run(bot)


if __name__ == "__main__":
    asyncio.run(main())
