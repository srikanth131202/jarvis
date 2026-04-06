"""
commands/remind_cmds.py — Reminder Commands
Lightweight reminder scheduler using threading.
"""

import threading
import time
import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import USER_NAME
from utils.logger import log


class ReminderCommands:
    """Sets time-based reminders that fire a console alert (and TTS if available)."""

    def __init__(self):
        self._reminders: list[dict] = []

    def set_reminder(self, target: str, params: dict = {}) -> str:
        """
        Schedule a reminder.
        target  → reminder message
        params  → { "time": "HH:MM" } or { "seconds": N }
        """
        message = target or "Reminder!"

        # Determine delay
        if "seconds" in params:
            delay = int(params["seconds"])
            label = f"{delay} second(s)"
        elif "time" in params:
            delay = self._seconds_until(params["time"])
            label = params["time"]
            if delay < 0:
                return f"That time has already passed, {USER_NAME}."
        else:
            delay = 60   # Default: 1 minute
            label = "1 minute"

        # Fire in background thread
        t = threading.Thread(
            target=self._fire,
            args=(message, delay),
            daemon=True,
        )
        t.start()
        self._reminders.append({"message": message, "delay": delay, "thread": t})

        log(f"Reminder set: '{message}' in {delay}s")
        return f"Reminder set for {label}: '{message}', {USER_NAME}."

    def list_reminders(self) -> str:
        active = [r for r in self._reminders if r["thread"].is_alive()]
        if not active:
            return f"No active reminders, {USER_NAME}."
        items = "\n".join(f"  • {r['message']}" for r in active)
        return f"Active reminders:\n{items}"

    # ── Internals ─────────────────────────────────────────

    def _fire(self, message: str, delay: int):
        time.sleep(delay)
        alert = f"\n⏰ REMINDER: {message}"
        print(alert)
        log(f"Reminder fired: {message}")
        # Try TTS
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(f"Reminder, {USER_NAME}. {message}")
            engine.runAndWait()
        except Exception:
            pass   # Silent if TTS unavailable

    @staticmethod
    def _seconds_until(time_str: str) -> int:
        """Calculate seconds until HH:MM today (or tomorrow)."""
        now      = datetime.datetime.now()
        hh, mm   = map(int, time_str.split(":"))
        target   = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if target <= now:
            target += datetime.timedelta(days=1)
        return int((target - now).total_seconds())
