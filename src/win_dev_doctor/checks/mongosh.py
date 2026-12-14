"""Check that mongosh (MongoDB Shell) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _mongosh_version() -> str | None:
    try:
        proc = subprocess.run(
            ["mongosh", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class MongoshCheck(BaseCheck):
    id = "mongosh"
    name = "MongoDB Shell"
    category = "toolchain"
    description = "Check whether mongosh (MongoDB Shell) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("mongosh"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="mongosh is not installed or not on PATH (skipped)",
                fix_hint="Install MongoDB Shell with `winget install MongoDB.Shell`.",
            )

        version = _mongosh_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="mongosh is on PATH but `mongosh --version` could not be read",
                fix_hint="Run `mongosh --version` in a terminal to see the error, or reinstall mongosh.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"mongosh is installed ({version})",
        )
