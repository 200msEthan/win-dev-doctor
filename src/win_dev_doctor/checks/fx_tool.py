"""Check that fx (terminal JSON viewer) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _fx_version() -> str | None:
    try:
        proc = subprocess.run(
            ["fx", "--version"],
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


class FxToolCheck(BaseCheck):
    id = "fx_tool"
    name = "fx"
    category = "toolchain"
    description = "Check whether fx (terminal JSON viewer) is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        if not shutil.which("fx"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="fx is not installed or not on PATH (skipped)",
                fix_hint="Install fx with `winget install antonmedv.fx` or `scoop install fx`.",
            )

        version = _fx_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="fx is on PATH but `fx --version` could not be read",
                fix_hint="Run `fx --version` in a terminal to see the error, or reinstall fx.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"fx is installed ({version})",
        )
