"""
core/assistant.py — The Brain of Jarvis
Orchestrates voice I/O, AI responses, and command execution.
"""

import random
import sys
import os

# Make sure root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import (
    JARVIS_NAME, USER_NAME, GREETINGS,
    EXIT_COMMANDS, WAKE_WORD, WAKE_WORD_ENABLED
)
from core.voice   import VoiceEngine
from core.ai      import AIEngine
from core.executor import CommandExecutor
from utils.logger  import log


class Jarvis:
    """Central orchestrator — ties every module together."""

    def __init__(self):
        log("Jarvis initializing…")
        self.voice    = VoiceEngine()
        self.ai       = AIEngine()
        self.executor = CommandExecutor()
        self.running  = False

        greeting = random.choice(GREETINGS)
        print(f"\n🤖 {JARVIS_NAME}: {greeting}\n")
        self.voice.speak(greeting)

    # ── Public run modes ──────────────────────────────────

    def run_voice_mode(self):
        """Continuous voice-activated loop."""
        self.running = True
        print("🎤 Voice mode active. "
              f"{'Say «' + WAKE_WORD + '» to activate.' if WAKE_WORD_ENABLED else 'Listening continuously.'}\n")

        while self.running:
            try:
                if WAKE_WORD_ENABLED:
                    print("⏳ Waiting for wake word…", end="\r")
                    raw = self.voice.listen()
                    if not raw or WAKE_WORD not in raw.lower():
                        continue
                    print("✅ Wake word detected!          ")
                    self.voice.speak("Yes, Sir?")

                user_input = self.voice.listen()
                if user_input:
                    self._process(user_input)

            except KeyboardInterrupt:
                self._shutdown()

    def run_text_mode(self):
        """Keyboard-input fallback — great for testing."""
        self.running = True
        print("⌨️  Text mode active. Type your command (or 'exit' to quit).\n")

        while self.running:
            try:
                user_input = input(f"You › ").strip()
                if user_input:
                    self._process(user_input)
            except (KeyboardInterrupt, EOFError):
                self._shutdown()

    # ── Internal processing ───────────────────────────────

    def _process(self, user_input: str):
        """Pipeline: input → AI → parse → execute → speak."""
        log(f"User said: {user_input}")

        # Exit check
        if any(cmd in user_input.lower() for cmd in EXIT_COMMANDS):
            self._shutdown()
            return

        print(f"\n👤 You   : {user_input}")

        # Get AI response (text + optional JSON command)
        response_text, command = self.ai.process(user_input)

        print(f"🤖 Jarvis: {response_text}\n")
        self.voice.speak(response_text)

        # Execute system command if present
        if command:
            result = self.executor.execute(command)
            if result:
                print(f"⚙️  Result: {result}")
                self.voice.speak(result)

    def _shutdown(self):
        farewell = f"Signing off. Have a productive day, {USER_NAME}."
        print(f"\n🤖 Jarvis: {farewell}")
        self.voice.speak(farewell)
        self.running = False
        sys.exit(0)
