"""
config.py — Jarvis Configuration
All settings in one place. Easy to tune, Sir.
"""

import os

# ── Identity ──────────────────────────────────────────────
JARVIS_NAME = "Jarvis"
USER_NAME   = "Sir"

# ── AI Backend ────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
AI_MODEL          = "claude-sonnet-4-20250514"
AI_MAX_TOKENS     = 1024

# ── Voice Settings ────────────────────────────────────────
TTS_RATE    = 175          # Words per minute (pyttsx3)
TTS_VOLUME  = 1.0          # 0.0 – 1.0
TTS_VOICE   = "male"       # 'male' | 'female'  (best-effort)

STT_LANGUAGE      = "en-US"
STT_TIMEOUT       = 5      # seconds to wait for speech
STT_PHRASE_LIMIT  = 10     # max seconds per phrase

# ── Wake Word ─────────────────────────────────────────────
WAKE_WORD         = "jarvis"
WAKE_WORD_ENABLED = True

# ── System ────────────────────────────────────────────────
LOG_ENABLED  = True
LOG_FILE     = "jarvis.log"
SAFE_MODE    = True        # Require confirmation for destructive actions

# ── App Paths (Windows defaults; update for macOS/Linux) ──
APP_PATHS = {
    "chrome":      "chrome",
    "firefox":     "firefox",
    "vscode":      "code",
    "notepad":     "notepad",
    "explorer":    "explorer",
    "terminal":    "cmd",
    "spotify":     "spotify",
    "calculator":  "calc",
    "paint":       "mspaint",
}

# ── Greeting Messages ─────────────────────────────────────
GREETINGS = [
    f"Good day, {USER_NAME}. All systems are operational.",
    f"Welcome back, {USER_NAME}. Ready to assist.",
    f"Online and fully operational, {USER_NAME}.",
]

# ── Exit Commands ─────────────────────────────────────────
EXIT_COMMANDS = ["exit", "quit", "goodbye", "bye", "shutdown jarvis", "stop"]
