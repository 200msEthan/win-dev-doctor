"""Check that chezmoi (dotfiles manager) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _chezmoi_version() -> str | None:
    try:
        proc = subprocess.run(
            ["chezmoi", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class ChezmoiCheck(BaseCheck):
    id = "chezmoi"
    name = "chezmoi"
    category = "toolchain"
    description = "Check whether chezmoi (dotfiles manager) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("chezmoi"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="chezmoi is not installed or not on PATH (skipped)",
                fix_hint="Install chezmoi with `winget install twpayne.chezmoi`.",
            )

        version = _chezmoi_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="chezmoi is on PATH but `chezmoi --version` could not be read",
                fix_hint="Run `chezmoi --version` in a terminal to see the error, or reinstall chezmoi.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"chezmoi is installed ({version})",
        )
