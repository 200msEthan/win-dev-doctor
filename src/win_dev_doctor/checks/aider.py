"""Check Aider CLI availability and version."""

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
    return lines[0] if lines else None


class AiderCheck(BaseCheck):
    id = "aider"
    name = "Aider CLI"
    category = "ai"
    description = "Check whether aider is on PATH and report its version."

    def run(self) -> CheckResult:
        exe = which_tool("aider")
        if not exe:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="aider not found on PATH",
                fix_hint="Install Aider with `uv tool install aider-chat` or `pip install aider-chat`.",
            )

        version = _version(exe)
        if not version:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="aider is on PATH but version could not be read",
                details=[f"Executable: {exe}"],
                fix_hint="Run `aider --version` to verify the Aider CLI installation.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=version,
            details=[f"Executable: {exe}"],
        )
