"""
plugins/plugin_loader.py — Dynamic Plugin Discovery & Management
Scans the /plugins directory and auto-loads every JarvisPlugin subclass.
"""

import importlib
import importlib.util
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from plugins.plugin_base import JarvisPlugin, PluginResult
from utils.logger import log

PLUGINS_DIR = os.path.dirname(__file__)


class PluginManager:
    """Discovers, loads, and dispatches plugins."""

    def __init__(self):
        self.plugins: list[JarvisPlugin] = []
        self._load_all()

    # ── Discovery ─────────────────────────────────────────

    def _load_all(self):
        """Scan plugins/ for .py files and instantiate every JarvisPlugin."""
        for filename in sorted(os.listdir(PLUGINS_DIR)):
            if filename.startswith("_") or not filename.endswith(".py"):
                continue
            if filename in ("plugin_base.py", "plugin_loader.py"):
                continue

            module_name = filename[:-3]
            self._load_module(module_name)

        log(f"PluginManager: {len(self.plugins)} plugin(s) loaded.")
        for p in self.plugins:
            log(f"  → {p.name} ({p.description})")

    def _load_module(self, module_name: str):
        filepath = os.path.join(PLUGINS_DIR, f"{module_name}.py")
        spec     = importlib.util.spec_from_file_location(module_name, filepath)
        module   = importlib.util.module_from_spec(spec)

        try:
            spec.loader.exec_module(module)
        except Exception as e:
            log(f"Failed to load plugin '{module_name}': {e}", "ERROR")
            return

        # Find all JarvisPlugin subclasses in this module
        for attr_name in dir(module):
            cls = getattr(module, attr_name)
            if (
                isinstance(cls, type)
                and issubclass(cls, JarvisPlugin)
                and cls is not JarvisPlugin
                and getattr(cls, "enabled", True)
            ):
                try:
                    instance = cls()
                    self.plugins.append(instance)
                except Exception as e:
                    log(f"Failed to instantiate plugin {attr_name}: {e}", "ERROR")

    # ── Dispatch ──────────────────────────────────────────

    def dispatch(self, user_input: str, params: dict = {}) -> PluginResult | None:
        """
        Find the first matching plugin and call its handle().
        Returns None if no plugin matches.
        """
        for plugin in self.plugins:
            if plugin.matches(user_input):
                log(f"Plugin matched: {plugin.name}")
                try:
                    return plugin.handle(user_input, params)
                except Exception as e:
                    log(f"Plugin '{plugin.name}' error: {e}", "ERROR")
                    return PluginResult(
                        speech=f"The {plugin.name} plugin encountered an error.",
                        success=False,
                    )
        return None

    # ── Introspection ─────────────────────────────────────

    def list_plugins(self) -> list[dict]:
        return [
            {
                "name":        p.name,
                "description": p.description,
                "triggers":    p.triggers,
                "version":     p.version,
                "author":      p.author,
            }
            for p in self.plugins
        ]

    def get_plugin(self, name: str) -> JarvisPlugin | None:
        return next((p for p in self.plugins if p.name == name), None)

    def enable(self, name: str):
        p = self.get_plugin(name)
        if p:
            p.enabled = True

    def disable(self, name: str):
        p = self.get_plugin(name)
        if p:
            p.enabled = False
