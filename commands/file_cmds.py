"""
commands/file_cmds.py — File Operation Commands
Create, delete, and search files.
"""

import os
import glob
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import USER_NAME
from utils.logger import log


class FileCommands:

    # ── Create File ───────────────────────────────────────

    def create_file(self, target: str, params: dict = {}) -> str:
        """Create a file at `target` path with optional content."""
        path    = os.path.expanduser(target)
        content = params.get("content", "")

        log(f"Creating file: {path}")
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"File created at {path}, {USER_NAME}."
        except PermissionError:
            return f"Permission denied: cannot create {path}."
        except Exception as e:
            log(f"create_file error: {e}")
            return f"Failed to create file: {e}"

    # ── Delete File ───────────────────────────────────────

    def delete_file(self, target: str, params: dict = {}) -> str:
        """Delete a file at `target` path."""
        path = os.path.expanduser(target)
        log(f"Deleting file: {path}")
        try:
            if os.path.isfile(path):
                os.remove(path)
                return f"File {path} deleted, {USER_NAME}."
            elif os.path.isdir(path):
                return (f"'{path}' is a directory. "
                        "I won't delete directories without explicit confirmation.")
            else:
                return f"File not found: {path}"
        except PermissionError:
            return f"Permission denied: cannot delete {path}."
        except Exception as e:
            log(f"delete_file error: {e}")
            return f"Failed to delete file: {e}"

    # ── Search Files ──────────────────────────────────────

    def search_files(self, target: str, params: dict = {}) -> str:
        """Search for files matching `target` pattern in a given directory."""
        search_dir = params.get("directory", os.path.expanduser("~"))
        pattern    = os.path.join(search_dir, "**", f"*{target}*")

        log(f"Searching for '{target}' in {search_dir}")
        try:
            matches = glob.glob(pattern, recursive=True)[:10]   # Cap at 10 results
            if matches:
                result_str = "\n  ".join(matches)
                return f"Found {len(matches)} match(es):\n  {result_str}"
            else:
                return f"No files matching '{target}' found in {search_dir}."
        except Exception as e:
            log(f"search_files error: {e}")
            return f"Search failed: {e}"
