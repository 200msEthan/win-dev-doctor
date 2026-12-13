"""Check that oha (HTTP load tester) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _oha_version() -> str | None:
    try:
        proc = subprocess.run(
            ["oha", "--version"],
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


class OhaCheck(BaseCheck):
    id = "oha"
    name = "oha"
    category = "toolchain"
    description = "Check whether oha (HTTP load tester) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("oha"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="oha is not installed or not on PATH (skipped)",
                fix_hint="Install oha with `winget install hatoo.oha` or `cargo install oha`.",
            )

        version = _oha_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="oha is on PATH but `oha --version` could not be read",
                fix_hint="Run `oha --version` in a terminal to see the error, or reinstall oha.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"oha is installed ({version})",
        )
