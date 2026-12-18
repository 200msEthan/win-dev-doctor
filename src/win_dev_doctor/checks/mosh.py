"""Check that mosh (the mobile shell) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _mosh_version(path: str) -> str | None:
    try:
        proc = subprocess.run(
            [path, "--version"],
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


class MoshCheck(BaseCheck):
    id = "mosh"
    name = "mosh"
    category = "toolchain"
    description = "Check whether mosh (mobile shell) is on PATH and report its version."
    order = 66

    def run(self) -> CheckResult:
        path = shutil.which("mosh")
        if not path:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="mosh is not installed or not on PATH (skipped)",
                fix_hint=(
                    "mosh has no native Windows build; install it inside WSL (for example "
                    "`sudo apt install mosh`) if you keep remote shells open over unstable networks."
                ),
            )

        version = _mosh_version(path)
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="mosh is on PATH but `mosh --version` could not be read",
                fix_hint="Run `mosh --version` in a terminal to see the error, or reinstall mosh.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"mosh is installed ({version})",
        )
