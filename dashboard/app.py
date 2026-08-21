"""
Dashboard Module (Flask)
==========================
Web dashboard jo database se live parking status padh kar
browser mein dikhata hai. app.py (jo camera/detection chalata hai)
se independently chal sakta hai -- dono database file share karte hain.

Run:
    python dashboard/app.py
Then open:
    http://localhost:5000
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify, render_template  # noqa: E402
from config import config  # noqa: E402
from database import queries  # noqa: E402
from database.db import init_db  # noqa: E402

app = Flask(__name__)


@app.route("/")
def dashboard():
    return render_template("dashboard.html", refresh_ms=config.DASHBOARD_REFRESH_MS)


@app.route("/api/status")
def api_status():
    slots = queries.get_current_status()
    summary = queries.get_summary()
    return jsonify({"summary": summary, "slots": slots})


@app.route("/api/chart-data")
def api_chart_data():
    return jsonify(queries.get_hourly_occupancy(hours_back=12))


@app.route("/api/history")
def api_history():
    return jsonify(queries.get_recent_history(limit=50))


if __name__ == "__main__":
    init_db()
    app.run(host=config.DASHBOARD_HOST, port=config.DASHBOARD_PORT, debug=True)
