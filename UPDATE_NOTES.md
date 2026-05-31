# MoniTestingBot — Update Notes (Merge from RwaJsonUploaderRobot)

## Changed files (replace these in your existing project)

| File | Status | What changed |
|------|--------|---------------|
| `main.py`   | **modified** | /moni JSON-response support, /stop now actually stops the loop, thumb upload fixed (URL **or** photo), YouTube + generic yt-dlp hardened, storage backed by Supabase |
| `core.py`   | **modified** | `download_video` no longer hard-codes cookies/aria2c when missing; `send_vid` thumb fallback safer |
| `requirements.txt` | **modified** | added `supabase`, `Pillow` |
| `db.py`     | **NEW** | Supabase wrapper for users / channels / plans, transparent file fallback |
| `SUPABASE_SCHEMA.sql` | **NEW** | run once in Supabase SQL editor |
| `UPDATE_NOTES.md` | **NEW** | this file |

## How to deploy

1. Drop these files into your existing project (overwrite the old ones).
2. `pip install -r requirements.txt`  (installs `supabase` + `Pillow`).
3. To enable Supabase, set env vars on Koyeb / Render / Heroku:
   - `SUPABASE_URL` = `https://xxxx.supabase.co`
   - `SUPABASE_KEY` = **service_role** key (not anon)
   - Run `SUPABASE_SCHEMA.sql` in Supabase SQL editor.
   - If you don't set these, the bot falls back to `subscription_data.txt` and
     `channels_data.json` exactly like before — no breakage.

## What's new / fixed

### 1. `/moni` now handles JSON-response TXTs (RWA feature merged)
   - Original behaviour preserved: TXT with `title: https://...` lines downloads normally.
   - **NEW**: if a line's URL returns a JSON payload of the shape
     `{"success": true, "data": {"links": [{"url": "...", "title": "...", "type": "video|pdf"}, ...]}}`
     the bot **expands it** into individual download entries before processing.
   - Both kinds can be mixed in the same TXT.

### 2. `/stop` actually stops
   - Old behaviour: `os.execl` restarted the whole process (often hung).
   - New: sets a per-chat flag the `/moni` loop checks before each item, so the
     current item finishes cleanly then halts.
   - Added `/restart` (admin only, private) for the old hard-restart behaviour.

### 3. Thumbnail upload fixed
   - You can now send either a **photo** OR an **image URL** OR `no`.
   - Photo / URL is downloaded, normalized to JPEG via Pillow, and passed to Telegram.
   - If the thumb file doesn't exist when uploading the video, Telegram auto-generates one (no more crash).

### 4. YouTube download fixed
   - Cookies are used only if `youtube_cookies.txt` actually exists (no crash if missing).
   - Added `--extractor-args "youtube:player_client=android,web"` which bypasses most "Sign in to confirm you're not a bot" errors.
   - aria2c only used if installed (no more crash on hosts without it).

### 5. Almost all social media via yt-dlp generic
   - The generic `else` branch now routes anything not specifically handled
     through yt-dlp with sensible defaults: `--no-warnings --no-playlist
     --merge-output-format mp4`, cookies if available.
   - Instagram now works for *any* URL (stories, highlights, etc.), not just `/reel/`, `/p/`, `/tv/`.
   - This automatically covers: Threads, Reddit, Snapchat, Kick, LinkedIn, Twitch clips, Streamable, Bitchute, Rumble, Odysee, Bilibili, Niconico, Pinterest, Tumblr, Dailymotion, Vimeo, etc. (anything yt-dlp supports).

### 6. Supabase-backed storage
   - `db.py` provides drop-in `read_subscription_data / write_subscription_data /
     read_channels_data / write_channels_data` — same signatures, so the rest of
     `main.py` is unchanged.
   - Works without Supabase too (file fallback).

## Known limitations / next steps

- I could not runtime-test the Telegram bot here. Smoke-tested with `python -m py_compile`.
- Recommend testing in this order: `/start` → `/myplan` → `/add_channel` (storage) → `/moni` with a small TXT (one URL) → `/stop` mid-batch → thumb upload.
- If you want plan tiers ("basic / pro / premium"), the `subscriptions.plan`
  column is already in the schema — wire it up in `/myplan` / `/adduser` when needed.
