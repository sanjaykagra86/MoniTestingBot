from flask import Flask, jsonify
import time

app = Flask(__name__)

# Track start time for uptime
start_time = time.time()

@app.route('/')
def home():
    return "Service Running ✔️"

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "uptime_seconds": round(time.time() - start_time, 2)
    })

@app.route('/stats')
def stats():
    current_time = time.time()
    uptime = current_time - start_time
    return jsonify({
        "uptime_seconds": round(uptime, 2),
        "uptime_minutes": round(uptime / 60, 2),
        "uptime_hours": round(uptime / 3600, 4)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
