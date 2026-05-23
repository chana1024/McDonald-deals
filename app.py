from flask import Flask, render_template, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import asyncio
import os
import json
from datetime import datetime
from mcp_client import claim_coupons

app = Flask(__name__)

log_messages = []

def add_log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{ts}] {msg}"
    log_messages.append(full_msg)
    if len(log_messages) > 100:
        log_messages.pop(0)

scheduler = BackgroundScheduler()
scheduler.start()

CONFIG_FILE = "config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"token": "", "server_cmd": "npx -y mcd-mcp-server", "schedule_time": "10:00"}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

def scheduled_job():
    config = load_config()
    token = config.get("token")
    cmd = config.get("server_cmd")
    if not token:
        add_log("Scheduled run skipped: No token configured.")
        return
        
    add_log("Starting scheduled coupon claim...")
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(claim_coupons(token, cmd))
        loop.close()
        
        if result['status'] == 'success':
            add_log(f"Claim successful:\n{result['message']}")
        else:
            add_log(f"Claim failed:\n{result['message']}")
    except Exception as e:
        add_log(f"Error during scheduled job: {str(e)}")

def init_scheduler():
    config = load_config()
    schedule_time = config.get("schedule_time", "10:00")
    try:
        hour, minute = map(int, schedule_time.split(':'))
        scheduler.add_job(id='daily_claim', func=scheduled_job, trigger='cron', hour=hour, minute=minute, replace_existing=True)
        add_log(f"Scheduler initialized. Next run daily at {schedule_time}.")
    except Exception as e:
        add_log(f"Failed to initialize scheduler: {str(e)}")

init_scheduler()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/config", methods=["GET"])
def get_config():
    return jsonify(load_config())

@app.route("/api/config", methods=["POST"])
def update_config():
    data = request.json
    config = load_config()
    if 'token' in data: config['token'] = data['token']
    if 'server_cmd' in data: config['server_cmd'] = data['server_cmd']
    if 'schedule_time' in data: config['schedule_time'] = data['schedule_time']
        
    save_config(config)
    init_scheduler()
    add_log("Configuration updated.")
    return jsonify({"status": "success"})

@app.route("/api/claim", methods=["POST"])
def manual_claim():
    config = load_config()
    token = config.get("token")
    cmd = config.get("server_cmd")
    if not token:
        add_log("Manual claim failed: No token provided.")
        return jsonify({"status": "error", "message": "No token provided"})
    
    add_log("Starting manual coupon claim via MCP...")
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(claim_coupons(token, cmd))
        loop.close()
        
        if result['status'] == 'success':
            add_log(f"Manual claim successful: {result['message']}")
        else:
            add_log(f"Manual claim failed: {result['message']}")
            
        return jsonify(result)
    except Exception as e:
        add_log(f"Error during manual claim: {str(e)}")
        return jsonify({"status": "error", "message": str(e)})

@app.route("/api/logs", methods=["GET"])
def get_logs():
    return jsonify({"logs": log_messages})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
