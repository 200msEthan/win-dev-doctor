"""Check Cursor CLI availability and version."""

from __future__ import annotations

import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status
from win_dev_doctor.tool_lookup import which_tool


def _version(exe: str) -> str | None:
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None
    lines = (proc.stdout.strip() or proc.stderr.strip()).splitlines()
    return lines[0].strip() if lines and lines[0].strip() else None


class CursorCheck(BaseCheck):
    id = "cursor"
    name = "Cursor CLI"
    category = "ai"
    description = "Check whether the cursor CLI is on PATH and report its version."

    def run(self) -> CheckResult:
        exe = which_tool("cursor")
        if not exe:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="cursor not found on PATH",
                fix_hint=(
                    "Install Cursor and run 'Shell Command: Install cursor command in PATH' "
                    "from the Command Palette."
                ),
            )

        version = _version(exe)
        if not version:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="cursor is on PATH but version could not be read",
                details=[f"Executable: {exe}"],
                fix_hint="Run `cursor --version` to verify the Cursor CLI installation.",
            )

        summary = version if version.lower().startswith("cursor") else f"Cursor {version}"
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=summary,
            details=[f"Executable: {exe}"],
        )
