"""
plugins/plugin_base.py — Plugin Architecture
Every Jarvis plugin inherits from JarvisPlugin.
Drop a new .py in /plugins and it's auto-loaded. No config needed.
"""

from abc import ABC, abstractmethod


class JarvisPlugin(ABC):
    """
    Base class for all Jarvis plugins.

    To create a new plugin:
        1. Create a file in /plugins/ (e.g. plugins/my_plugin.py)
        2. Subclass JarvisPlugin
        3. Implement the required properties and handle() method
        4. Jarvis auto-discovers it on startup — no registration needed.

    Example
    -------
    class WeatherPlugin(JarvisPlugin):
        name        = "weather"
        description = "Fetches current weather"
        triggers    = ["weather", "temperature", "forecast"]

        def handle(self, user_input, params):
            ...
            return PluginResult(speech="It's sunny, Sir.", data={...})
    """

    # ── Required class-level metadata ─────────────────────
    name:        str       # unique identifier  e.g. "weather"
    description: str       # one-liner          e.g. "Fetches weather data"
    triggers:    list[str] # keywords that activate this plugin

    # ── Optional ──────────────────────────────────────────
    version:  str = "1.0.0"
    author:   str = "Jarvis System"
    enabled:  bool = True

    @abstractmethod
    def handle(self, user_input: str, params: dict) -> "PluginResult":
        """
        Process the user's input and return a PluginResult.

        Parameters
        ----------
        user_input : str   The full text the user said
        params     : dict  Any structured params extracted by the AI

        Returns
        -------
        PluginResult
        """

    def matches(self, user_input: str) -> bool:
        """Return True if any trigger keyword is in the user input."""
        lower = user_input.lower()
        return any(t in lower for t in self.triggers)

    def __repr__(self):
        return f"<Plugin: {self.name} v{self.version}>"


class PluginResult:
    """Structured return value from a plugin."""

    def __init__(
        self,
        speech:  str,
        data:    dict   = None,
        command: dict   = None,
        display: str    = None,  # Optional rich text for dashboard
        success: bool   = True,
    ):
        self.speech  = speech           # What Jarvis says aloud
        self.data    = data or {}       # Raw data (for dashboard / logging)
        self.command = command          # Optional system command dict
        self.display = display or speech
        self.success = success

    def __repr__(self):
        return f"<PluginResult speech={self.speech!r} success={self.success}>"
