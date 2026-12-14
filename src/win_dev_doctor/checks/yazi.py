"""Check that yazi (terminal file manager) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _yazi_version() -> str | None:
    try:
        proc = subprocess.run(
            ["yazi", "--version"],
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


class YaziCheck(BaseCheck):
    id = "yazi"
    name = "Yazi"
    category = "toolchain"
    description = "Check whether yazi (terminal file manager) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("yazi"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="yazi is not installed or not on PATH (skipped)",
                fix_hint="Install Yazi with `winget install sxyazi.yazi`.",
            )

        version = _yazi_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="yazi is on PATH but `yazi --version` could not be read",
                fix_hint="Run `yazi --version` in a terminal to see the error, or reinstall Yazi.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"yazi is installed ({version})",
        )
