from flask import Flask, jsonify
import time

app = Flask(__name__)

# Track start time for uptime
start_time = time.time()
request_count = 0
bot_sleeping = False  # Sleep mode flag
start_time = time.time()
request_count = 0

# Utility function for service stats
def service_stats():
    uptime = time.time() - start_time
    return {
        "uptime": {
            "seconds": round(uptime, 2),
            "minutes": round(uptime / 60, 2),
            "hours": round(uptime / 3600, 4)
        },
        "requests_served": request_count,
        "service_name": "Advanced Flask Service",
        "version": "3.0.0",
        "developer": "Sanjay Kagra"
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
    request_count += 1():
    global request_count
    request_count += 1

@app.route('/')
def home():
    return "Service Online ✔️ — Updated Version"

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "details": service_stats()
    })

@app.route('/stats')
def stats():
    return jsonify(service_stats())

@app.route('/ping')
def ping():
    return jsonify({"response": "pong", "timestamp": time.time()})

@app.route('/info')
def info():
    return jsonify({
        "service": "Flask Monitoring API",
        "features": ["health-check", "uptime", "request counter", "ping", "detailed stats"],
        "maintainer": "Sanjay Kagra"
    })

@app.route('/time')
def time_now():
    return jsonify({
        "epoch": time.time(),
        "readable": time.ctime(),
        "timezone": "UTC"
    })

@app.route('/meta')
def meta():
    return jsonify({
        "python_version": "3.x",
        "framework": "Flask",
        "environment": "production-ready"
    })

@app.route('/sleep')
def sleep_bot():
    global bot_sleeping
    bot_sleeping = True
    return jsonify({"status": "sleeping", "message": "Bot is now in sleep mode 😴"})

@app.route('/wake')
def wake_bot():
    global bot_sleeping
    bot_sleeping = False
    return jsonify({"status": "awake", "message": "Bot is now awake 😁🔥"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)(host="0.0.0.0", port=8080)
