"""
utils/logger.py — Simple Logger
Timestamped logging to console and file.
"""

import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


def log(message: str, level: str = "INFO"):
    """Write a timestamped log entry."""
    try:
        from config import LOG_ENABLED, LOG_FILE
    except ImportError:
        LOG_ENABLED = True
        LOG_FILE    = "jarvis.log"

    if not LOG_ENABLED:
        return

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry     = f"[{timestamp}] [{level}] {message}"

    # Append to log file
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass   # Never crash because of logging

    # Also print if log level is warning or error
    if level in ("WARNING", "ERROR"):
        print(f"[{level}] {message}")
