"""
Supabase-only storage layer for MoniTestingBot.

ALL bot data (premium users, admins, allowed channels, cookies) lives in
Supabase. No local JSON / TXT fallback files — that is exactly what caused
data to silently disappear before.

Required env vars (set in Koyeb / Render / Heroku):
    SUPABASE_URL = https://<project>.supabase.co
    SUPABASE_KEY = <service_role key>   (NOT the anon key)
    OWNER_ID     = <your Telegram user id>

Run SUPABASE_SCHEMA.sql once in the Supabase SQL editor before starting the bot.
"""
import logging
from datetime import datetime, timezone

from vars import SUPABASE_URL, SUPABASE_KEY, OWNER_ID

log = logging.getLogger("db")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

_supabase = None

def _client():
    """Lazy supabase client — raises a loud error if env vars are missing."""
    global _supabase
    if _supabase is not None:
        return _supabase
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "❌ SUPABASE_URL / SUPABASE_KEY env vars are not set. "
            "Set them on your host and restart the bot."
        )
    from supabase import create_client
    _supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    log.info("✅ Supabase client initialised")
    return _supabase


# ============================ PREMIUM USERS ============================
def read_subscription_data():
    """Returns list of [user_id_str, expiration_date_str]."""
    try:
        res = _client().table("subscriptions").select("user_id,expiration_date").execute()
        return [[r["user_id"], r["expiration_date"]] for r in (res.data or [])]
    except Exception as e:
        log.error(f"read_subscription_data failed: {e}")
        return []


def is_premium(user_id) -> bool:
    """Owner + every admin is implicitly premium too."""
    uid = str(user_id)
    if uid == str(OWNER_ID):
        return True
    if is_admin(user_id):
        return True
    try:
        res = _client().table("subscriptions").select("user_id").eq("user_id", uid).execute()
        return bool(res.data)
    except Exception as e:
        log.error(f"is_premium failed: {e}")
        return False


def get_user_plan(user_id):
    """Returns dict {expiration_date, plan} or None."""
    try:
        res = _client().table("subscriptions").select("*").eq("user_id", str(user_id)).execute()
        if res.data:
            return res.data[0]
    except Exception as e:
        log.error(f"get_user_plan failed: {e}")
    return None


def add_user(user_id, expiration_date, plan="premium"):
    try:
        _client().table("subscriptions").upsert({
            "user_id": str(user_id),
            "expiration_date": str(expiration_date),
            "plan": plan,
        }).execute()
        return True
    except Exception as e:
        log.error(f"add_user failed: {e}")
        return False


def remove_user(user_id):
    uid = str(user_id)
    try:
        _client().table("subscriptions").delete().eq("user_id", uid).execute()
        # also cascade — remove any channels this user added
        remove_channels_by_user(uid)
        return True
    except Exception as e:
        log.error(f"remove_user failed: {e}")
        return False


# write_subscription_data kept for backward compat with any old call sites.
def write_subscription_data(data):
    try:
        existing = _client().table("subscriptions").select("user_id").execute().data or []
        existing_ids = {r["user_id"] for r in existing}
        new_ids = {str(row[0]) for row in data}
        for uid in existing_ids - new_ids:
            _client().table("subscriptions").delete().eq("user_id", uid).execute()
        for row in data:
            _client().table("subscriptions").upsert({
                "user_id": str(row[0]),
                "expiration_date": str(row[1]) if len(row) > 1 else "",
            }).execute()
    except Exception as e:
        log.error(f"write_subscription_data failed: {e}")


# ============================ ADMINS ============================
def read_admins():
    try:
        res = _client().table("admins").select("user_id").execute()
        return [r["user_id"] for r in (res.data or [])]
    except Exception as e:
        log.error(f"read_admins failed: {e}")
        return []


def is_admin(user_id) -> bool:
    uid = str(user_id)
    if uid == str(OWNER_ID):
        return True
    try:
        res = _client().table("admins").select("user_id").eq("user_id", uid).execute()
        return bool(res.data)
    except Exception as e:
        log.error(f"is_admin failed: {e}")
        return False


def add_admin(user_id):
    try:
        _client().table("admins").upsert({"user_id": str(user_id)}).execute()
        return True
    except Exception as e:
        log.error(f"add_admin failed: {e}")
        return False


def remove_admin(user_id):
    uid = str(user_id)
    if uid == str(OWNER_ID):
        return False  # never demote owner
    try:
        _client().table("admins").delete().eq("user_id", uid).execute()
        # cascade — remove channels added by this user
        remove_channels_by_user(uid)
        return True
    except Exception as e:
        log.error(f"remove_admin failed: {e}")
        return False


# ============================ CHANNELS ============================
def read_channels_data():
    """Returns list of channel_id strings."""
    try:
        res = _client().table("allowed_channels").select("channel_id").execute()
        return [r["channel_id"] for r in (res.data or [])]
    except Exception as e:
        log.error(f"read_channels_data failed: {e}")
        return []


def read_channels_full():
    """Returns list of dicts {channel_id, added_by, created_at}."""
    try:
        res = _client().table("allowed_channels").select("*").execute()
        return res.data or []
    except Exception as e:
        log.error(f"read_channels_full failed: {e}")
        return []


def is_channel_allowed(channel_id) -> bool:
    try:
        res = _client().table("allowed_channels").select("channel_id").eq("channel_id", str(channel_id)).execute()
        return bool(res.data)
    except Exception as e:
        log.error(f"is_channel_allowed failed: {e}")
        return False


def add_channel(channel_id, added_by=None):
    try:
        _client().table("allowed_channels").upsert({
            "channel_id": str(channel_id),
            "added_by": str(added_by) if added_by is not None else None,
        }).execute()
        return True
    except Exception as e:
        log.error(f"add_channel failed: {e}")
        return False


def remove_channel(channel_id):
    try:
        _client().table("allowed_channels").delete().eq("channel_id", str(channel_id)).execute()
        return True
    except Exception as e:
        log.error(f"remove_channel failed: {e}")
        return False


def remove_channels_by_user(user_id):
    try:
        _client().table("allowed_channels").delete().eq("added_by", str(user_id)).execute()
        return True
    except Exception as e:
        log.error(f"remove_channels_by_user failed: {e}")
        return False


def remove_all_channels():
    try:
        # delete-all needs a filter; use a tautology
        _client().table("allowed_channels").delete().neq("channel_id", "__none__").execute()
        return True
    except Exception as e:
        log.error(f"remove_all_channels failed: {e}")
        return False


def write_channels_data(channels):
    """Backward-compat full replace."""
    try:
        existing = read_channels_data()
        new_set = {str(c) for c in channels}
        for cid in set(existing) - new_set:
            remove_channel(cid)
        for cid in new_set - set(existing):
            add_channel(cid)
    except Exception as e:
        log.error(f"write_channels_data failed: {e}")


# ============================ COOKIES ============================
def read_cookie_data(domain):
    try:
        res = _client().table("cookies").select("cookies_text").eq("domain", domain).execute()
        if res.data:
            return res.data[0]["cookies_text"]
    except Exception as e:
        log.error(f"read_cookie_data failed for {domain}: {e}")
    return None


def write_cookie_data(domain, cookies_text):
    try:
        _client().table("cookies").upsert({
            "domain": domain,
            "cookies_text": cookies_text,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).execute()
        return True
    except Exception as e:
        log.error(f"write_cookie_data failed for {domain}: {e}")
        return False
