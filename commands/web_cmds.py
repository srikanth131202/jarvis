"""
commands/web_cmds.py — Web Commands
Opens browser searches and fetches quick info.
"""

import webbrowser
import urllib.parse
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import USER_NAME
from utils.logger import log


class WebCommands:

    SEARCH_ENGINES = {
        "google":    "https://www.google.com/search?q=",
        "bing":      "https://www.bing.com/search?q=",
        "duckduckgo":"https://duckduckgo.com/?q=",
        "youtube":   "https://www.youtube.com/results?search_query=",
    }
    DEFAULT_ENGINE = "google"

    def search(self, target: str, params: dict = {}) -> str:
        """Open a web search for `target` in the default browser."""
        query  = target.strip()
        engine = params.get("engine", self.DEFAULT_ENGINE).lower()
        base   = self.SEARCH_ENGINES.get(engine, self.SEARCH_ENGINES[self.DEFAULT_ENGINE])
        url    = base + urllib.parse.quote_plus(query)

        log(f"Web search: '{query}' via {engine} → {url}")
        try:
            webbrowser.open(url)
            return f"Searching {engine.capitalize()} for '{query}', {USER_NAME}."
        except Exception as e:
            log(f"web_search error: {e}")
            return f"Could not open browser: {e}"

    def open_url(self, target: str, params: dict = {}) -> str:
        """Open a specific URL."""
        url = target if target.startswith("http") else f"https://{target}"
        log(f"Opening URL: {url}")
        try:
            webbrowser.open(url)
            return f"Opening {url}, {USER_NAME}."
        except Exception as e:
            return f"Failed to open URL: {e}"
