"""
commands/system_cmds.py — System-Level Commands
Handles app launching, shutdown, restart, volume control.
"""

import subprocess
import platform
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import APP_PATHS, USER_NAME
from utils.logger import log

OS = platform.system()   # 'Windows' | 'Darwin' | 'Linux'


class SystemCommands:

    # ── Open Application ──────────────────────────────────

    def open_app(self, target: str, params: dict = {}) -> str:
        app = target.lower().strip()
        cmd = APP_PATHS.get(app, app)   # Fallback: use name directly

        log(f"Opening app: {cmd}")
        try:
            if OS == "Windows":
                subprocess.Popen(["start", cmd], shell=True)
            elif OS == "Darwin":   # macOS
                subprocess.Popen(["open", "-a", cmd])
            else:                  # Linux
                subprocess.Popen([cmd])

            return f"{target.capitalize()} launched successfully, {USER_NAME}."
        except FileNotFoundError:
            return f"Application '{target}' not found on this system."
        except Exception as e:
            log(f"open_app error: {e}")
            return f"Failed to open {target}: {e}"

    # ── Shutdown ──────────────────────────────────────────

    def shutdown(self, target: str = "", params: dict = {}) -> str:
        delay = params.get("delay", 0)
        log(f"Initiating shutdown with delay={delay}s")
        try:
            if OS == "Windows":
                subprocess.run(["shutdown", "/s", "/t", str(delay)])
            elif OS in ("Darwin", "Linux"):
                subprocess.run(["sudo", "shutdown", "-h", f"+{delay // 60 or 'now'}"])
            return f"System shutdown initiated, {USER_NAME}."
        except Exception as e:
            return f"Shutdown failed: {e}"

    # ── Restart ───────────────────────────────────────────

    def restart(self, target: str = "", params: dict = {}) -> str:
        log("Initiating restart")
        try:
            if OS == "Windows":
                subprocess.run(["shutdown", "/r", "/t", "0"])
            elif OS in ("Darwin", "Linux"):
                subprocess.run(["sudo", "shutdown", "-r", "now"])
            return f"Restarting now, {USER_NAME}."
        except Exception as e:
            return f"Restart failed: {e}"

    # ── Volume Control ────────────────────────────────────

    def set_volume(self, target: str = "", params: dict = {}) -> str:
        level = int(params.get("level", 50))
        level = max(0, min(100, level))   # Clamp 0–100
        log(f"Setting volume to {level}%")
        try:
            if OS == "Windows":
                # Uses nircmd if available, else PowerShell
                ps_cmd = (
                    f"$obj = New-Object -com WScript.Shell; "
                    f"1..50 | ForEach-Object {{ $obj.SendKeys([char]174) }}; "
                    f"$vol = [math]::Round({level} / 2); "
                    f"1..$vol | ForEach-Object {{ $obj.SendKeys([char]175) }}"
                )
                subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True)
            elif OS == "Darwin":
                subprocess.run(["osascript", "-e", f"set volume output volume {level}"])
            else:   # Linux (amixer)
                subprocess.run(["amixer", "-q", "sset", "Master", f"{level}%"])
            return f"Volume set to {level}%, {USER_NAME}."
        except Exception as e:
            return f"Volume control failed: {e}"
