"""Joyst Corporation — Pro Web Control Panel for Python 3.11 Engine."""
import json
import os
import secrets
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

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
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
_EXECUTOR = ThreadPoolExecutor(max_workers=2)


def _is_authed() -> bool:
    if not PANEL_PIN:
        return True
    if session.get("joyst_auth") is True:
        return True
    return request.headers.get("X-Panel-Pin", "").strip() == PANEL_PIN


@app.route("/login", methods=["GET", "POST"])
def login():
    if not PANEL_PIN or _is_authed():
        return redirect(url_for("index"))
    error = ""
    if request.method == "POST":
        pin = (request.form.get("pin") or "").strip()
        if pin == PANEL_PIN:
            session["joyst_auth"] = True
            return redirect(url_for("index"))
        error = "Invalid Access PIN. Please try again."
    return render_template("login.html", error=error)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
def index():
    if not _is_authed():
        return redirect(url_for("login"))
    return render_template("index.html", auth_enabled=bool(PANEL_PIN))


@app.get("/api/state")
def api_state():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    try:
        st = json.loads(android_engine.status_json())
    except Exception:
        st = {}
    try:
        raw_accs = json.loads(android_engine.accounts_json())
        if isinstance(raw_accs, dict):
            raw_accs = raw_accs.get("accounts", [])
        accs = []
        for idx, row in enumerate(raw_accs if isinstance(raw_accs, list) else [], start=1):
            if isinstance(row, dict):
                name = str(row.get("nickname") or row.get("name") or f"Guest {idx}").strip()
                uid = str(row.get("uid") or "").strip()
                accs.append(f"{name} ({uid})" if uid else name)
            else:
                accs.append(str(row))
    except Exception:
        accs = []
    try:
        raw_logs = json.loads(android_engine.logs_json())
        if isinstance(raw_logs, dict):
            raw_logs = raw_logs.get("logs", [])
        logs = [str(x) for x in (raw_logs if isinstance(raw_logs, list) else [])]
    except Exception:
        logs = []
    st["accounts"] = accs
    st["logs"] = logs
    st["ready"] = bool(getattr(android_engine, "_INITIALIZED", True))
    return jsonify(st)


@app.post("/api/create")
def api_create():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    body = request.get_json(silent=True) or {}
    guild_id = str(body.get("guild_id", "")).strip()
    region = str(body.get("region", "IND")).strip() or "IND"
    _EXECUTOR.submit(android_engine.generate, 4, "Joyst", region, guild_id)
    return jsonify({"ok": True})


@app.post("/api/start")
def api_start():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    body = request.get_json(silent=True) or {}
    guild_id = str(body.get("guild_id", "")).strip()
    region = str(body.get("region", "IND")).strip() or "IND"
    _EXECUTOR.submit(android_engine.start, guild_id, region)
    return jsonify({"ok": True})


@app.post("/api/stop")
def api_stop():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    _EXECUTOR.submit(android_engine.stop)
    return jsonify({"ok": True})


@app.post("/api/purge")
def api_purge():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    _EXECUTOR.submit(android_engine.delete_all_bots)
    return jsonify({"ok": True})


@app.post("/api/clear_logs")
def api_clear_logs():
    if not _is_authed():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    android_engine.clear_logs()
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
