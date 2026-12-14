"""Check that typst (document compiler) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _typst_version() -> str | None:
    try:
        proc = subprocess.run(
            ["typst", "--version"],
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


class TypstCheck(BaseCheck):
    id = "typst"
    name = "Typst"
    category = "toolchain"
    description = "Check whether typst (document compiler) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("typst"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="typst is not installed or not on PATH (skipped)",
                fix_hint="Install Typst with `winget install Typst.Typst`.",
            )

        version = _typst_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="typst is on PATH but `typst --version` could not be read",
                fix_hint="Run `typst --version` in a terminal to see the error, or reinstall Typst.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"typst is installed ({version})",
        )
