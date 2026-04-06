"""
plugins/fun_plugin.py — Fun & Entertainment Plugin
Tells jokes, gives motivational quotes, plays music searches.
"""

import urllib.request
import json
import random
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from plugins.plugin_base import JarvisPlugin, PluginResult
from utils.logger import log

BACKUP_JOKES = [
    ("Why do programmers prefer dark mode?", "Because light attracts bugs, Sir."),
    ("Why did the computer show up at work late?", "It had a hard drive."),
    ("What does a baby computer call its dad?", "Data."),
    ("Why was the JavaScript developer sad?", "Because he didn't know how to null his feelings."),
    ("Why do Java programmers wear glasses?", "Because they don't C#."),
]

QUOTES = [
    "The only way to do great work is to love what you do. — Steve Jobs",
    "Talk is cheap. Show me the code. — Linus Torvalds",
    "Any sufficiently advanced technology is indistinguishable from magic. — Arthur C. Clarke",
    "The best way to predict the future is to invent it. — Alan Kay",
    "First, solve the problem. Then, write the code. — John Johnson",
    "It's not a bug — it's an undocumented feature.",
    "Sometimes you gotta run before you can walk. — Tony Stark",
]


class FunPlugin(JarvisPlugin):
    name        = "fun"
    description = "Jokes, quotes, and entertainment"
    triggers    = ["joke", "funny", "laugh", "quote", "motivate", "inspire",
                   "cheer me up", "entertain"]
    version     = "1.0.0"
    author      = "Jarvis System"

    def handle(self, user_input: str, params: dict) -> PluginResult:
        text = user_input.lower()

        if "quote" in text or "motivat" in text or "inspir" in text:
            return self._quote()
        else:
            return self._joke()

    def _joke(self) -> PluginResult:
        try:
            url = "https://official-joke-api.appspot.com/random_joke"
            with urllib.request.urlopen(url, timeout=4) as r:
                data   = json.loads(r.read())
                setup  = data["setup"]
                punch  = data["punchline"]
        except Exception:
            setup, punch = random.choice(BACKUP_JOKES)

        speech  = f"{setup} … {punch}"
        display = f"😄 {setup}\n👉 {punch}"
        return PluginResult(speech=speech, display=display,
                            data={"setup": setup, "punchline": punch})

    def _quote(self) -> PluginResult:
        quote   = random.choice(QUOTES)
        speech  = quote
        display = f"💡 {quote}"
        return PluginResult(speech=speech, display=display, data={"quote": quote})


class MathPlugin(JarvisPlugin):
    """Evaluate simple math expressions safely."""
    name        = "math"
    description = "Evaluate math expressions"
    triggers    = ["calculate", "what is", "compute", "math", "how much is",
                   "solve", "equals"]
    version     = "1.0.0"
    author      = "Jarvis System"

    SAFE_CHARS = set("0123456789+-*/()., eE%^")

    def handle(self, user_input: str, params: dict) -> PluginResult:
        expr = self._extract(user_input)
        if not expr:
            return PluginResult(
                speech="I couldn't find a math expression in that, Sir.",
                success=False,
            )
        try:
            # Safe eval: only allow safe characters
            if not all(c in self.SAFE_CHARS for c in expr.replace(" ", "")):
                raise ValueError("Unsafe expression")
            result = eval(expr, {"__builtins__": {}}, {})
            speech = f"{expr} equals {result}"
            return PluginResult(speech=speech, display=f"🔢 {expr} = {result}",
                                data={"expression": expr, "result": result})
        except Exception as e:
            return PluginResult(
                speech=f"I couldn't evaluate that expression, Sir: {e}",
                success=False,
            )

    def _extract(self, text: str) -> str:
        """Strip trigger words and return the math part."""
        for kw in ["calculate", "compute", "what is", "how much is", "solve", "math"]:
            text = text.lower().replace(kw, "")
        return text.strip().strip("?").strip()
