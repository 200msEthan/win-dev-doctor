"""Check Gemini CLI availability and its optional user settings file."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from win_dev_doctor.mcp_setup import _JSONC_COMMENTS
from win_dev_doctor.models import BaseCheck, CheckResult, Status
from win_dev_doctor.tool_lookup import which_tool


def _version(exe: str) -> str | None:
    try:
        # Gemini CLI starts Node.js, so its first run can take a few seconds.
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None
    lines = (proc.stdout.strip() or proc.stderr.strip()).splitlines()
    return lines[0] if lines else None


def _settings_status() -> tuple[bool, str]:
    """Validate settings.json as Gemini CLI does: comments are fine, trailing commas are not."""
    home = os.getenv("GEMINI_CLI_HOME")
    settings = (Path(home) if home else Path.home()) / ".gemini" / "settings.json"
    try:
        raw = settings.read_text(encoding="utf-8")
        # Blank the comments out, so that an error keeps its line and column.
        text = _JSONC_COMMENTS.sub(
            lambda token: token[1] or "".join(c if c in "\r\n" else " " for c in token[0]), raw
        )
        data = json.loads(text)
    except FileNotFoundError:
        return True, "No optional settings.json, using defaults."
    except json.JSONDecodeError as exc:
        return False, f"Invalid JSON in settings.json at line {exc.lineno}, column {exc.colno}."
    except (OSError, ValueError, RecursionError):
        return False, "Could not read settings.json as UTF-8 JSON."
    if not isinstance(data, dict):
        return False, "Expected a JSON object in settings.json."
    return True, "User settings.json is valid."


class GeminiCheck(BaseCheck):
    id = "gemini"
    name = "Gemini CLI"
    category = "ai"
    description = "Check the Gemini CLI version and validate user settings.json syntax."

    def run(self) -> CheckResult:
        exe = which_tool("gemini")
        if not exe:
            return CheckResult(self.id, self.name, self.category, Status.INFO, "gemini not found on PATH")

        version = _version(exe)
        valid, note = _settings_status()
        hints = []
        if not version:
            hints.append("Run gemini --version to check the installation.")
        if not valid:
            hints.append("Correct the Gemini CLI settings.json. It allows comments, but no trailing commas.")
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.WARN if hints else Status.OK,
            summary=f"Gemini CLI {version}" if version else "Gemini CLI version unavailable",
            details=[note],
            fix_hint=" ".join(hints) or None,
        )
