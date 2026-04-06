"""
web/dashboard.py — Jarvis Web Dashboard
Flask server exposing a live HUD at http://localhost:5000
Provides REST API + WebSocket for real-time updates.
Run standalone: python web/dashboard.py
Or integrated: JarvisDashboard().start() in a background thread.
"""

import sys
import os
import json
import threading
import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from flask import Flask, render_template, jsonify, request
    from flask_socketio import SocketIO, emit
    FLASK_OK = True
except ImportError:
    FLASK_OK = False

from config import JARVIS_NAME, USER_NAME
from utils.logger import log

# ── State store (in-memory ring buffer) ───────────────────
MAX_LOG_ENTRIES = 100

class JarvisState:
    """Shared mutable state visible to both Jarvis core and the dashboard."""
    def __init__(self):
        self.log:      list[dict] = []
        self.stats:    dict       = {}
        self.plugins:  list[dict] = []
        self.last_cmd: str        = ""
        self.last_resp: str       = ""
        self.uptime_start         = datetime.datetime.now()
        self._lock = threading.Lock()

    def add_log(self, role: str, message: str):
        entry = {
            "time":    datetime.datetime.now().strftime("%H:%M:%S"),
            "role":    role,
            "message": message,
        }
        with self._lock:
            self.log.append(entry)
            if len(self.log) > MAX_LOG_ENTRIES:
                self.log.pop(0)

    def uptime(self) -> str:
        delta = datetime.datetime.now() - self.uptime_start
        h, rem = divmod(int(delta.total_seconds()), 3600)
        m, s   = divmod(rem, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"

# Global state singleton
state = JarvisState()


class JarvisDashboard:
    """Wraps Flask+SocketIO for the web dashboard."""

    def __init__(self):
        if not FLASK_OK:
            log("Flask / flask-socketio not installed. Dashboard disabled.")
            return

        # Use absolute paths to templates and static folders
        base_dir = os.path.dirname(os.path.abspath(__file__))
        template_dir = os.path.join(base_dir, "templates")
        static_dir = os.path.join(base_dir, "static")
        
        self.app = Flask(__name__, template_folder=template_dir,
                         static_folder=static_dir)
        self.app.config["SECRET_KEY"] = "jarvis-secret-2025"
        self.sio = SocketIO(self.app, cors_allowed_origins="*",
                            async_mode="threading", logger=False, engineio_logger=False)
        
        # Command processor callback (to be set by main.py)
        self.command_processor = None
        
        self._register_routes()
        self._register_socket_events()

    def _register_routes(self):
        app = self.app

        @app.route("/")
        def index():
            return render_template("dashboard.html",
                                   name=JARVIS_NAME, user=USER_NAME)

        @app.route("/api/status")
        def api_status():
            return jsonify({
                "name":      JARVIS_NAME,
                "uptime":    state.uptime(),
                "log":       state.log[-20:],
                "stats":     state.stats,
                "plugins":   state.plugins,
                "last_cmd":  state.last_cmd,
                "last_resp": state.last_resp,
            })

        @app.route("/api/command", methods=["POST"])
        def api_command():
            data = request.get_json(force=True)
            cmd  = data.get("command", "").strip()
            if not cmd:
                return jsonify({"error": "No command provided"}), 400

            state.add_log("user", cmd)
            state.last_cmd = cmd
            
            # Process command if callback is set
            if self.command_processor:
                try:
                    result = self.command_processor(cmd)
                    state.last_resp = result.get("speech", "")
                    return jsonify(result)
                except Exception as e:
                    return jsonify({"error": str(e), "speech": "Command processing failed"}), 500
            
            return jsonify({"status": "queued", "command": cmd})

        @app.route("/api/logs")
        def api_logs():
            return jsonify(state.log)

        @app.route("/api/plugins")
        def api_plugins():
            return jsonify(state.plugins)

    def _register_socket_events(self):
        @self.sio.on("connect")
        def on_connect():
            emit("status", {"uptime": state.uptime(), "log": state.log[-10:]})

    def push_update(self, role: str, message: str):
        """Call from Jarvis core to push live updates to the browser."""
        state.add_log(role, message)
        if FLASK_OK and hasattr(self, "sio"):
            self.sio.emit("log_entry", {
                "time":    datetime.datetime.now().strftime("%H:%M:%S"),
                "role":    role,
                "message": message,
            })

    def start(self, port: int = 5000, debug: bool = False):
        """Start the dashboard in a daemon thread."""
        if not FLASK_OK:
            print("⚠️  Dashboard unavailable — install Flask & flask-socketio")
            return

        def _run():
            log(f"Dashboard starting on http://localhost:{port}")
            self.sio.run(self.app, host="0.0.0.0", port=port,
                         debug=debug, use_reloader=False, log_output=False)

        t = threading.Thread(target=_run, daemon=True)
        t.start()
        print(f"🌐 Dashboard live → http://localhost:{port}")


# ── Standalone run ────────────────────────────────────────
if __name__ == "__main__":
    dash = JarvisDashboard()
    dash.start()
