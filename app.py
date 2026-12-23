"""Joyst Corporation — 24/7 Web Control Panel for Python 3.11 Engine."""
import json
import os
import sys
from pathlib import Path

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

os.environ["SURESH_ENGINE_DIR"] = str(BASE_DIR)
os.environ["LUCKYHUB_ROOT"] = str(DATA_DIR)
os.environ["CODEX_DATA_DIR"] = str(DATA_DIR)
os.environ["SURESH_DATA_DIR"] = str(DATA_DIR)
os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import android_engine  # noqa: E402

PANEL_PIN = os.environ.get("PANEL_PIN", "").strip()

app = Flask(__name__)


def _check_pin():
    if not PANEL_PIN:
        return True
    return request.headers.get("X-Panel-Pin", "").strip() == PANEL_PIN


@app.get("/")
def index():
    return render_template("index.html", pin_required=bool(PANEL_PIN))


@app.get("/api/state")
def api_state():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    try:
        st = json.loads(android_engine.status_json())
    except Exception:
        st = {}
    try:
        accs = json.loads(android_engine.accounts_json()).get("accounts", [])
    except Exception:
        accs = []
    try:
        logs = json.loads(android_engine.logs_json(0, 80)).get("logs", [])
    except Exception:
        logs = []
    st["accounts"] = accs
    st["logs"] = logs
    st["ready"] = bool(getattr(android_engine, "_INITIALIZED", True))
    return jsonify(st)


@app.post("/api/create")
def api_create():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    body = request.get_json(silent=True) or {}
    guild_id = str(body.get("guild_id", "")).strip()
    region = str(body.get("region", "IND")).strip() or "IND"
    android_engine.generate(4, "Joyst", region, guild_id)
    return jsonify({"ok": True})


@app.post("/api/start")
def api_start():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    body = request.get_json(silent=True) or {}
    guild_id = str(body.get("guild_id", "")).strip()
    region = str(body.get("region", "IND")).strip() or "IND"
    android_engine.start(guild_id, region)
    return jsonify({"ok": True})


@app.post("/api/stop")
def api_stop():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    android_engine.stop()
    return jsonify({"ok": True})


@app.post("/api/purge")
def api_purge():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    android_engine.delete_all_bots()
    return jsonify({"ok": True})


@app.post("/api/clear_logs")
def api_clear_logs():
    if not _check_pin():
        return jsonify({"ok": False, "error": "Invalid PIN"}), 401
    android_engine.clear_logs()
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
