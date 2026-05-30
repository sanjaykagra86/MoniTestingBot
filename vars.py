# Sanjay Kagra 
# Add your details here and then deploy by clicking on HEROKU Deploy button
import os

API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "").strip()
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()

if not API_ID or not API_HASH or not BOT_TOKEN:
    raise RuntimeError("API_ID, API_HASH, and BOT_TOKEN environment variables are required")

WEBHOOK = os.environ.get("WEBHOOK", "false").lower() in {"1", "true", "yes", "on"}
PORT = int(os.environ.get("PORT", 8080))  # Default to 8080 if not set
