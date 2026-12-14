"""Check that atuin (shell history sync) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _atuin_version() -> str | None:
    try:
        proc = subprocess.run(
            ["atuin", "--version"],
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


class AtuinCheck(BaseCheck):
    id = "atuin"
    name = "Atuin"
    category = "toolchain"
    description = "Check whether atuin (shell history sync) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("atuin"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="atuin is not installed or not on PATH (skipped)",
                fix_hint="Install Atuin with `winget install Atuinsh.Atuin` or `cargo install atuin`.",
            )

        version = _atuin_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="atuin is on PATH but `atuin --version` could not be read",
                fix_hint="Run `atuin --version` in a terminal to see the error, or reinstall Atuin.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"atuin is installed ({version})",
        )
