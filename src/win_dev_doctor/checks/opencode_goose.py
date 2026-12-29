"""Check OpenCode / Goose AI coding CLI availability and version."""

from __future__ import annotations

import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status
from win_dev_doctor.tool_lookup import which_tool

_TOOLS = ("opencode", "goose")


def _version(exe: str) -> str | None:
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None
    lines = (proc.stdout.strip() or proc.stderr.strip()).splitlines()
    return lines[0] if lines else None


class OpenCodeGooseCheck(BaseCheck):
    id = "opencode-goose"
    name = "OpenCode / Goose CLI"
    category = "ai"
    description = "Check whether opencode or goose AI coding CLI is on PATH and report its version."

    def run(self) -> CheckResult:
        found: list[tuple[str, str]] = []
        for name in _TOOLS:
            exe = which_tool(name)
            if exe:
                found.append((name, exe))

        if not found:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Neither opencode nor goose found on PATH",
                fix_hint="Install OpenCode or Goose if you want to use them from the terminal.",
            )

        versions: list[str] = []
        details: list[str] = []
        hints: list[str] = []
        for name, exe in found:
            ver = _version(exe)
            details.append(f"{name}: {exe}")
            if ver:
                versions.append(ver if ver.lower().startswith(name) else f"{name} {ver}")
            else:
                versions.append(f"{name} (version unavailable)")
                hints.append(f"Run `{name} --version` to verify the {name} CLI installation.")

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.WARN if hints else Status.OK,
            summary=", ".join(versions),
            details=details,
            fix_hint=" ".join(hints) or None,
        )
