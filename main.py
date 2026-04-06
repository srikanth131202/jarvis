"""
J.A.R.V.I.S Phase 2 - Plugins + Web Dashboard
Usage:
    python main.py            # Voice mode
    python main.py --text     # Keyboard mode
    python main.py --text --web  # Keyboard + dashboard
"""
import sys, os, random, threading, json
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from config import JARVIS_NAME, USER_NAME, GREETINGS, EXIT_COMMANDS, WAKE_WORD, WAKE_WORD_ENABLED
from core.voice    import VoiceEngine
from core.ai       import AIEngine
from core.executor import CommandExecutor
from plugins.plugin_loader import PluginManager
from utils.logger  import log

BANNER = """
========================================================
       J.A.R.V.I.S. — Phase 2 Initialized
========================================================
  [OK] Voice Interface     — Ready
  [OK] System Control      — Standby
  [OK] Plugin Engine       — Scanning
  [OK] Web Dashboard       — Initializing
========================================================
"""

class Jarvis:
    def __init__(self, web=False):
        log("Jarvis Phase 2 starting")
        self.voice     = VoiceEngine()
        self.ai        = AIEngine()
        self.executor  = CommandExecutor()
        self.plugins   = PluginManager()
        self.running   = False
        self.dashboard = None
        self._state    = None

        if web:
            self._start_dashboard()

        greeting = random.choice(GREETINGS)
        print(f"\n🤖 {JARVIS_NAME}: {greeting}")
        self.voice.speak(greeting)
        self._log_to_dash("jarvis", greeting)
        names = ", ".join(p.name for p in self.plugins.plugins)
        print(f"🔌 {len(self.plugins.plugins)} plugin(s): {names}")

    def _start_dashboard(self):
        try:
            from web.dashboard import JarvisDashboard, state
            
            self.dashboard = JarvisDashboard()
            self._state = state
            self._state.plugins = self.plugins.list_plugins()
            
            # Set command processor callback for dashboard
            self.dashboard.command_processor = self._process_and_return
            
            # Start dashboard in background
            self.dashboard.start(port=5000, debug=False)
            print("\n🌐 Dashboard ready: http://127.0.0.1:5000")
        except Exception as e:
            print(f"⚠️  Dashboard error: {e}")
            import traceback
            traceback.print_exc()

    def _log_to_dash(self, role, message):
        if self._state:
            self._state.add_log(role, message)
        if self.dashboard and hasattr(self.dashboard, "push_update"):
            self.dashboard.push_update(role, message)

    def _process_and_return(self, user_input: str) -> dict:
        """Process command and return response dict for API."""
        log(f"User: {user_input}")
        self._log_to_dash("user", user_input)
        
        # Check for exit
        if any(c in user_input.lower() for c in EXIT_COMMANDS):
            return {"speech": f"Signing off. Have a productive day, {USER_NAME}.", "system_action": "shutdown"}
        
        # Try plugins first
        plugin_result = self.plugins.dispatch(user_input)
        if plugin_result:
            speech = plugin_result.speech
            self._log_to_dash("jarvis", speech)
            self.voice.speak(speech)
            if self._state and plugin_result.data:
                self._state.stats.update(plugin_result.data)
            return {"speech": speech, "plugin": plugin_result.name if hasattr(plugin_result, 'name') else "plugin"}
        
        # Fall back to AI
        speech, command = self.ai.process(user_input)
        self._log_to_dash("jarvis", speech)
        self.voice.speak(speech)
        
        # Execute command if present
        if command:
            result = self.executor.execute(command)
            if result:
                self._log_to_dash("system", result)
                return {"speech": speech, "command_result": result}
        
        return {"speech": speech}

    def run_text_mode(self):
        self.running = True
        print("\n⌨️  Text mode active. Type 'exit' to quit.\n")
        while self.running:
            try:
                user_input = input("You › ").strip()
                if user_input:
                    self._process(user_input)
            except (KeyboardInterrupt, EOFError):
                self._shutdown()

    def run_voice_mode(self):
        self.running = True
        print(f"\n🎤 Voice mode. Wake word: «{WAKE_WORD}»\n")
        while self.running:
            try:
                if WAKE_WORD_ENABLED:
                    print("⏳ Listening for wake word…", end="\r")
                    raw = self.voice.listen()
                    if not raw or WAKE_WORD not in raw.lower():
                        continue
                    self.voice.speak("Yes, Sir?")
                user_input = self.voice.listen()
                if user_input:
                    self._process(user_input)
            except KeyboardInterrupt:
                self._shutdown()

    def _process(self, user_input):
        log(f"User: {user_input}")
        self._log_to_dash("user", user_input)
        if any(c in user_input.lower() for c in EXIT_COMMANDS):
            self._shutdown(); return
        print(f"\n👤 You   : {user_input}")

        plugin_result = self.plugins.dispatch(user_input)
        if plugin_result:
            speech  = plugin_result.speech
            command = plugin_result.command
            print(f"🤖 Jarvis: {speech}")
            if plugin_result.display != speech:
                print(f"   ╰ {plugin_result.display}")
            self.voice.speak(speech)
            self._log_to_dash("jarvis", speech)
            if self._state and plugin_result.data:
                self._state.stats.update(plugin_result.data)
        else:
            speech, command = self.ai.process(user_input)
            print(f"🤖 Jarvis: {speech}")
            self.voice.speak(speech)
            self._log_to_dash("jarvis", speech)

        if command:
            result = self.executor.execute(command)
            if result:
                print(f"⚙️  {result}")
                self._log_to_dash("system", result)
        print()

    def _shutdown(self):
        farewell = f"Signing off. Have a productive day, {USER_NAME}."
        print(f"\n🤖 Jarvis: {farewell}")
        self.voice.speak(farewell)
        self._log_to_dash("system", farewell)
        self.running = False
        sys.exit(0)

def main():
    print(BANNER)
    jarvis = Jarvis(web="--web" in sys.argv)
    if "--text" in sys.argv:
        jarvis.run_text_mode()
    else:
        jarvis.run_voice_mode()

if __name__ == "__main__":
    main()
