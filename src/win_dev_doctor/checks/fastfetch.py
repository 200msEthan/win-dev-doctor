"""Check that fastfetch or neofetch is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _fastfetch_version(binary: str = "fastfetch") -> str | None:
    try:
        proc = subprocess.run(
            [binary, "--version"],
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


class FastfetchCheck(BaseCheck):
    id = "fastfetch"
    name = "Fastfetch"
    category = "toolchain"
    description = "Check whether fastfetch or neofetch is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        binary = next((name for name in ("fastfetch", "neofetch") if shutil.which(name)), None)
        if binary is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="fastfetch / neofetch is not installed or not on PATH (skipped)",
                fix_hint="Install Fastfetch with `winget install Fastfetch-cli.Fastfetch`.",
            )

        version = _fastfetch_version(binary)
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary=f"{binary} is on PATH but `{binary} --version` could not be read",
                fix_hint=f"Run `{binary} --version` in a terminal to see the error, or reinstall Fastfetch.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"{binary} is installed ({version})",
        )
