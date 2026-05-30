# Sanjay Kagra 
# Add your details here and then deploy by clicking on HEROKU Deploy button
import os

DEFAULT_API_ID = "25773625"
DEFAULT_API_HASH = "137dc2742789fc81191a9bf7a25ff922"
DEFAULT_BOT_TOKEN = "7622803010:AAGTSmy5ItzGMn7p9Py5Fm5osYp93q-mbTk"

API_ID = int((os.environ.get("API_ID") or DEFAULT_API_ID).strip())
API_HASH = (os.environ.get("API_HASH") or DEFAULT_API_HASH).strip()
BOT_TOKEN = (os.environ.get("BOT_TOKEN") or DEFAULT_BOT_TOKEN).strip()

WEBHOOK = os.environ.get("WEBHOOK", "false").lower() in {"1", "true", "yes", "on"}
PORT = int(os.environ.get("PORT", 8080))  # Default to 8080 if not set
