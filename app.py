from flask import Flask, jsonify
import os
import time
import threading
import requests

app = Flask(__name__)

# Track start time for uptime
start_time = time.time()
request_count = 0
bot_sleeping = False
last_auto_ping = None

# Auto PING function every 10 minutes
AUTO_PING_URL = "https://progressive-helga-sanju-txt-to-video-bot-fef318fe.koyeb.app/ping"
PING_INTERVAL = 600

def auto_ping_loop():
    global last_auto_ping
    while True:
        try:
            requests.get(AUTO_PING_URL, timeout=15)
            last_auto_ping = time.ctime()
            print("Auto-Ping Sent:", last_auto_ping)
        except Exception as e:
            print("Auto-Ping Error:", e)
        time.sleep(PING_INTERVAL)

threading.Thread(target=auto_ping_loop, daemon=True).start()

def service_stats():
    uptime = time.time() - start_time
    return {
        "uptime": {
            "seconds": round(uptime, 2),
            "minutes": round(uptime / 60, 2),
            "hours": round(uptime / 3600, 4)
        },
        "requests_served": request_count,
        "service_name": "Video Downloader API",
        "version": "2.0.0",
        "developer": "SANJAY KAGRA",
        "last_auto_ping": last_auto_ping,
        "status": "active"
    }

@app.before_request
def check_sleep_mode():
    global bot_sleeping
    if bot_sleeping:
        return jsonify({
            "status": "sleeping",
            "message": "Bot is sleeping 😴 — use /wake to activate"
        }), 503

@app.before_request
def track_requests():
    global request_count
    request_count += 1

@app.route('/')
def home():
    return jsonify({
        "message": "Video Downloader API Online ✔️",
        "version": "2.0.0",
        "developer": "SANJAY KAGRA",
        "endpoints": {
            "/health": "Service health check",
            "/stats": "Detailed statistics",
            "/ping": "Ping service",
            "/info": "Service information",
            "/time": "Current time",
            "/meta": "Technical metadata",
            "/sleep": "Put service to sleep",
            "/wake": "Wake up service"
        }
    })

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy", 
        "service": "Video Downloader",
        "timestamp": time.time(),
        "details": service_stats()
    })

@app.route('/stats')
def stats():
    return jsonify(service_stats())

@app.route('/ping')
def ping():
    return jsonify({
        "response": "pong", 
        "timestamp": time.time(),
        "service": "Video Downloader API"
    })

@app.route('/info')
def info():
    return jsonify({
        "service": "Video Downloader API",
        "description": "High-speed video downloader service",
        "version": "2.0.0",
        "maintainer": "SANJAY KAGRA",
        "features": [
            "high_speed_downloads",
            "multiple_formats_support",
            "secure_processing",
            "real_time_conversion"
        ],
        "repository": "https://github.com/SanjayKagra86",
        "telegram": "https://telegram.me/Moni_Uploader_3bot"
    })

@app.route('/time')
def time_now():
    return jsonify({
        "epoch": time.time(),
        "readable": time.ctime(),
        "timezone": "UTC",
        "timestamp": time.time()
    })

@app.route('/meta')
def meta():
    return jsonify({
        "python_version": "3.x",
        "framework": "Flask",
        "environment": "production",
        "api_version": "2.0.0",
        "supported_protocols": ["HTTP", "HTTPS"],
        "encoding": "UTF-8"
    })

@app.route('/sleep')
def sleep_bot():
    global bot_sleeping
    bot_sleeping = True
    return jsonify({
        "status": "sleeping", 
        "message": "Service is now in sleep mode 😴",
        "timestamp": time.time()
    })

@app.route('/wake')
def wake_bot():
    global bot_sleeping
    bot_sleeping = False
    return jsonify({
        "status": "awake", 
        "message": "Service is now awake and active 😁🔥",
        "timestamp": time.time()
    })

@app.route('/status')
def status():
    return jsonify({
        "service": "Video Downloader",
        "status": "active" if not bot_sleeping else "sleeping",
        "uptime_seconds": round(time.time() - start_time, 2),
        "total_requests": request_count,
        "last_updated": time.ctime()
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
