# Sanjay Kagra
# Bot environment variables.
# Set these on Koyeb / Render / Heroku — do NOT keep real secrets in source.
import os

# Telegram core (defaults are placeholders — replace via env vars)
API_ID    = os.environ.get("API_ID", "25773625")
API_HASH  = os.environ.get("API_HASH", "137dc2742789fc81191a9bf7a25ff922")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "7622803010:AAGTSmy5ItzGMn7p9Py5Fm5osYp93q-mbTk")

# Bot owner — hardcoded default is an EXAMPLE id, change OWNER_ID env var to your real Telegram user id.
# The owner is super-admin: only the owner can promote / demote other admins.
OWNER_ID = int(os.environ.get("OWNER_ID", "5548106944"))

# Supabase (server-side). Use the SERVICE_ROLE key, NOT the anon key.
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()

# Optional web port for the aiohttp health endpoint
WEBHOOK = False
PORT = int(os.environ.get("PORT", "8080"))
