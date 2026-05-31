"""
Supabase-backed storage wrapper for MoniTestingBot.

Replaces subscription_data.txt and channels_data.json with Supabase tables,
but transparently falls back to local JSON/TXT files if Supabase env vars
are not set, so existing deployments keep working.

ENV VARS (set on Koyeb/Render/Heroku to enable Supabase):
    SUPABASE_URL          = https://xxxx.supabase.co
    SUPABASE_KEY          = service_role key  (NOT anon key — server side only)

SQL schema (run once in Supabase SQL editor — also see SUPABASE_SCHEMA.sql):
    create table if not exists public.subscriptions (
        user_id text primary key,
        expiration_date text not null,
        plan text default 'premium',
        created_at timestamptz default now()
    );
    create table if not exists public.allowed_channels (
        channel_id text primary key,
        added_by text,
        created_at timestamptz default now()
    );
    create table if not exists public.admins (
        user_id text primary key,
        added_at timestamptz default now()
    );
    create table if not exists public.cookies (
        domain text primary key,
        cookies_text text not null,
        updated_at timestamptz default now()
    );
"""
import os
import json
import logging

log = logging.getLogger("db")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()

_supabase = None
USE_SUPABASE = False

if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        _supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        USE_SUPABASE = True
        log.info("✅ Supabase enabled")
    except Exception as e:
        log.warning(f"⚠️  Supabase init failed, falling back to files: {e}")
        USE_SUPABASE = False

# File fallback paths (same as the old bot)
SUBSCRIPTION_FILE = "subscription_data.txt"
CHANNELS_FILE = "channels_data.json"


# ---------------- Subscriptions ----------------
def read_subscription_data():
    """Returns list of [user_id, expiration_date] pairs."""
    if USE_SUPABASE:
        try:
            res = _supabase.table("subscriptions").select("user_id,expiration_date").execute()
            return [[r["user_id"], r["expiration_date"]] for r in (res.data or [])]
        except Exception as e:
            log.error(f"Supabase read_subscription_data failed: {e}")
            return []
    # File fallback
    if not os.path.exists(SUBSCRIPTION_FILE):
        return []
    try:
        with open(SUBSCRIPTION_FILE, "r") as f:
            return [line.strip().split(",") for line in f if line.strip()]
    except Exception as e:
        log.error(f"File read_subscription_data failed: {e}")
        return []


def write_subscription_data(data):
    """data = list of [user_id, expiration_date]. Full-replace semantics."""
    if USE_SUPABASE:
        try:
            # Get current ids
            existing = _supabase.table("subscriptions").select("user_id").execute().data or []
            existing_ids = {r["user_id"] for r in existing}
            new_ids = {row[0] for row in data}
            # Delete removed
            for uid in existing_ids - new_ids:
                _supabase.table("subscriptions").delete().eq("user_id", uid).execute()
            # Upsert all
            for row in data:
                _supabase.table("subscriptions").upsert({
                    "user_id": row[0],
                    "expiration_date": row[1] if len(row) > 1 else "",
                }).execute()
            return
        except Exception as e:
            log.error(f"Supabase write_subscription_data failed: {e}")
    # File fallback
    try:
        with open(SUBSCRIPTION_FILE, "w") as f:
            for user in data:
                f.write(",".join(user) + "\n")
    except Exception as e:
        log.error(f"File write_subscription_data failed: {e}")


def add_user(user_id, expiration_date):
    data = read_subscription_data()
    data = [u for u in data if u[0] != str(user_id)]
    data.append([str(user_id), str(expiration_date)])
    write_subscription_data(data)


def remove_user(user_id):
    data = read_subscription_data()
    data = [u for u in data if u[0] != str(user_id)]
    write_subscription_data(data)


# ---------------- Channels ----------------
def read_channels_data():
    """Returns list of channel_id strings."""
    if USE_SUPABASE:
        try:
            res = _supabase.table("allowed_channels").select("channel_id").execute()
            return [r["channel_id"] for r in (res.data or [])]
        except Exception as e:
            log.error(f"Supabase read_channels_data failed: {e}")
            return []
    if not os.path.exists(CHANNELS_FILE):
        return []
    try:
        with open(CHANNELS_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        log.error(f"File read_channels_data failed: {e}")
        return []


def write_channels_data(channels):
    if USE_SUPABASE:
        try:
            existing = _supabase.table("allowed_channels").select("channel_id").execute().data or []
            existing_ids = {r["channel_id"] for r in existing}
            new_ids = {str(c) for c in channels}
            for cid in existing_ids - new_ids:
                _supabase.table("allowed_channels").delete().eq("channel_id", cid).execute()
            for cid in new_ids:
                _supabase.table("allowed_channels").upsert({"channel_id": cid}).execute()
            return
        except Exception as e:
            log.error(f"Supabase write_channels_data failed: {e}")
    try:
        with open(CHANNELS_FILE, "w") as f:
            json.dump(list(channels), f, indent=4)
    except Exception as e:
        log.error(f"File write_channels_data failed: {e}")


def add_channel(channel_id):
    chans = read_channels_data()
    if str(channel_id) not in chans:
        chans.append(str(channel_id))
        write_channels_data(chans)


def remove_channel(channel_id):
    chans = read_channels_data()
    chans = [c for c in chans if c != str(channel_id)]
    write_channels_data(chans)


# ---------------- Cookies ----------------
def read_cookie_data(domain):
    """Returns cookies_text for a given domain, or None."""
    if USE_SUPABASE:
        try:
            res = _supabase.table("cookies").select("cookies_text").eq("domain", domain).execute()
            if res.data:
                return res.data[0]["cookies_text"]
        except Exception as e:
            log.error(f"Supabase read_cookie_data failed: {e}")
    
    # File fallback
    file_map = {
        "youtube.com": "youtube_cookies.txt",
        "instagram.com": "instagram_cookies.txt"
    }
    filename = file_map.get(domain)
    if filename and os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                return f.read()
        except Exception as e:
            log.error(f"File read_cookie_data failed for {domain}: {e}")
    return None


def write_cookie_data(domain, cookies_text):
    """Saves cookies_text for a given domain."""
    if USE_SUPABASE:
        try:
            _supabase.table("cookies").upsert({
                "domain": domain,
                "cookies_text": cookies_text,
                "updated_at": "now()"
            }).execute()
            return
        except Exception as e:
            log.error(f"Supabase write_cookie_data failed: {e}")
            
    # File fallback
    file_map = {
        "youtube.com": "youtube_cookies.txt",
        "instagram.com": "instagram_cookies.txt"
    }
    filename = file_map.get(domain)
    if filename:
        try:
            with open(filename, "w") as f:
                f.write(cookies_text)
        except Exception as e:
            log.error(f"File write_cookie_data failed for {domain}: {e}")
