"""
core/executor.py — Command Executor
Routes parsed AI commands to the correct handler module.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import SAFE_MODE, USER_NAME
from utils.logger import log

from commands.system_cmds import SystemCommands
from commands.file_cmds   import FileCommands
from commands.web_cmds    import WebCommands
from commands.remind_cmds import ReminderCommands


class CommandExecutor:
    """Routes incoming command dicts to the appropriate handler."""

    DANGEROUS_ACTIONS = {"shutdown", "restart", "delete_file"}

    def __init__(self):
        self.system   = SystemCommands()
        self.files    = FileCommands()
        self.web      = WebCommands()
        self.reminders = ReminderCommands()

        # Dispatch table
        self._dispatch = {
            "open_app":     self.system.open_app,
            "shutdown":     self.system.shutdown,
            "restart":      self.system.restart,
            "set_volume":   self.system.set_volume,
            "create_file":  self.files.create_file,
            "delete_file":  self.files.delete_file,
            "search_files": self.files.search_files,
            "web_search":   self.web.search,
            "remind":       self.reminders.set_reminder,
        }

    def execute(self, command: dict) -> str | None:
        """
        Execute a command dict.
        Returns a feedback string or None.
        """
        if not command:
            return None

        action = command.get("action", "none").lower()
        target = command.get("target", "")
        params = command.get("params", {})

        log(f"Executing command: action={action}, target={target}, params={params}")

        # Safety gate for destructive operations
        if SAFE_MODE and action in self.DANGEROUS_ACTIONS:
            confirm = self._confirm(action, target)
            if not confirm:
                return f"Action '{action}' cancelled, {USER_NAME}."

        handler = self._dispatch.get(action)
        if handler:
            try:
                return handler(target=target, params=params)
            except Exception as e:
                log(f"Command execution error: {e}")
                return f"Command failed: {e}"
        else:
            log(f"Unknown action: {action}")
            return None

    def _confirm(self, action: str, target: str) -> bool:
        """Ask for terminal confirmation before dangerous actions."""
        prompt = (f"\n⚠️  SAFE MODE — Confirm '{action}'"
                  f"{' on ' + target if target else ''}? [y/N] › ")
        answer = input(prompt).strip().lower()
        return answer in ("y", "yes")
