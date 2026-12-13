"""Check that ninja (build tool) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _ninja_version() -> str | None:
    try:
        proc = subprocess.run(
            ["ninja", "--version"],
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


class NinjaCheck(BaseCheck):
    id = "ninja"
    name = "Ninja"
    category = "toolchain"
    description = "Check whether ninja (build tool) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("ninja"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="ninja is not installed or not on PATH (skipped)",
                fix_hint="Install Ninja with `winget install Ninja-build.Ninja`.",
            )

        version = _ninja_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="ninja is on PATH but `ninja --version` could not be read",
                fix_hint="Run `ninja --version` in a terminal to see the error, or reinstall Ninja.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"ninja is installed ({version})",
        )
