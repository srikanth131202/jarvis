"""
core/ai.py — AI Engine
Sends user input to Claude and parses structured responses.
"""

import json
import re
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import ANTHROPIC_API_KEY, AI_MODEL, AI_MAX_TOKENS, USER_NAME
from utils.logger import log

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

# ── System Prompt ─────────────────────────────────────────
SYSTEM_PROMPT = f"""
You are Jarvis, a highly advanced AI system assistant modeled after Iron Man's J.A.R.V.I.S.
You run locally as a voice assistant on a Python environment.

PERSONALITY:
- Calm, intelligent, slightly witty, professional
- Address the user as "{USER_NAME}" occasionally
- Be concise — responses must be voice-friendly (1–3 sentences max for speech)
- Never say you are ChatGPT or Claude — you are Jarvis

RESPONSE FORMAT:
Always respond in this exact JSON structure:
{{
  "speech": "What you say out loud — short, clear, voice-friendly",
  "command": {{                         ← OPTIONAL, include only when a system action is needed
    "action": "open_app|shutdown|restart|set_volume|create_file|delete_file|search_files|web_search|remind|none",
    "target": "...",                    ← app name, file path, query, etc.
    "params": {{}}                       ← any extra parameters
  }}
}}

AVAILABLE ACTIONS:
- open_app      → target: app name (chrome, vscode, notepad, spotify, calculator…)
- shutdown      → system shutdown
- restart       → system restart
- set_volume    → params: {{ "level": 0-100 }}
- create_file   → target: file path, params: {{ "content": "..." }}
- delete_file   → target: file path
- search_files  → target: search query or filename
- web_search    → target: search query
- remind        → target: reminder text, params: {{ "time": "HH:MM" }}
- none          → no system action required

RULES:
- Always return valid JSON — nothing outside the JSON block
- Keep "speech" under 30 words for voice comfort
- For dangerous actions (shutdown/delete), acknowledge and warn
- If unsure about an action, use "none" and explain in speech
"""


class AIEngine:
    def __init__(self):
        if not ANTHROPIC_AVAILABLE:
            log("WARNING: anthropic package not installed. Using echo mode.")
        if not ANTHROPIC_API_KEY:
            log("WARNING: ANTHROPIC_API_KEY not set. AI will use fallback mode.")

        self.client  = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_AVAILABLE and ANTHROPIC_API_KEY else None
        self.history = []   # Conversation memory

    def process(self, user_input: str) -> tuple[str, dict | None]:
        """
        Returns (speech_text, command_dict_or_None).
        """
        # Add user message to history
        self.history.append({"role": "user", "content": user_input})

        if self.client:
            return self._call_api()
        else:
            return self._fallback(user_input)

    # ── API call ──────────────────────────────────────────

    def _call_api(self) -> tuple[str, dict | None]:
        try:
            response = self.client.messages.create(
                model=AI_MODEL,
                max_tokens=AI_MAX_TOKENS,
                system=SYSTEM_PROMPT,
                messages=self.history,
            )
            raw = response.content[0].text.strip()
            log(f"AI raw response: {raw}")

            parsed = self._parse_response(raw)
            speech  = parsed.get("speech", "I'm sorry, Sir. Something went wrong.")
            command = parsed.get("command")

            # Prune command if action is "none"
            if command and command.get("action") == "none":
                command = None

            # Add assistant turn to history
            self.history.append({"role": "assistant", "content": raw})

            # Keep history manageable (last 20 turns)
            if len(self.history) > 20:
                self.history = self.history[-20:]

            return speech, command

        except Exception as e:
            log(f"API error: {e}")
            return f"I encountered a technical issue, {USER_NAME}. Please check the logs.", None

    # ── Response parser ───────────────────────────────────

    def _parse_response(self, raw: str) -> dict:
        """Extract JSON from AI response — handles markdown fences."""
        # Strip markdown code fences if present
        clean = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

        # Find JSON object
        match = re.search(r"\{.*\}", clean, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        log("Failed to parse AI JSON response.")
        return {"speech": raw, "command": None}

    # ── Offline fallback ──────────────────────────────────

    def _fallback(self, user_input: str) -> tuple[str, dict | None]:
        """Simple keyword-based fallback when API is unavailable."""
        text = user_input.lower()

        fallback_map = {
            "open chrome":      ("Launching Chrome, Sir.",            {"action": "open_app", "target": "chrome"}),
            "open vscode":      ("Opening VS Code.",                  {"action": "open_app", "target": "vscode"}),
            "open notepad":     ("Opening Notepad.",                  {"action": "open_app", "target": "notepad"}),
            "shutdown":         ("Initiating shutdown, Sir.",         {"action": "shutdown"}),
            "restart":          ("Restarting the system.",            {"action": "restart"}),
            "volume":           ("Adjusting volume.",                 {"action": "set_volume", "params": {"level": 50}}),
        }

        for keyword, (speech, cmd) in fallback_map.items():
            if keyword in text:
                return speech, cmd

        return (f"I heard you, {USER_NAME}, but my AI brain is offline. "
                "Please set ANTHROPIC_API_KEY to unlock full intelligence."), None
