"""Check that GitHub Copilot in the CLI (`gh copilot`) is available."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status

_INSTALL_HINT = (
    "Install it with `gh extension install github/gh-copilot` if you use Copilot from the terminal."
)


def _copilot_version(gh: str) -> tuple[bool, str] | None:
    """Return (succeeded, first output line), or None when `gh copilot` cannot be run."""
    try:
        proc = subprocess.run(
            [gh, "copilot", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
            # Never wait for an answer if gh asks a question.
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    output = (proc.stdout or proc.stderr).strip()
    first = output.splitlines()[0] if output else ""
    return proc.returncode == 0, first


class GhCopilotCheck(BaseCheck):
    id = "gh_copilot"
    name = "GitHub Copilot CLI"
    category = "toolchain"
    description = "Check whether `gh copilot --version` succeeds and report its version."
    order = 37

    def run(self) -> CheckResult:
        gh = shutil.which("gh")
        if not gh:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="GitHub CLI (gh) is not installed or not on PATH, so gh copilot was skipped",
                fix_hint=(
                    "Install gh from https://cli.github.com/, then run "
                    "`gh extension install github/gh-copilot` if you use Copilot from the terminal."
                ),
            )

        result = _copilot_version(gh)
        if result is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="`gh copilot --version` could not be run or timed out",
                fix_hint="Run `gh copilot --version` in a terminal to see the error.",
            )

        succeeded, first_line = result
        if not succeeded:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="gh copilot is not available (skipped)",
                details=[first_line] if first_line else [],
                fix_hint=_INSTALL_HINT,
            )

        version = first_line or "version not reported"
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"gh copilot is available ({version})",
        )
