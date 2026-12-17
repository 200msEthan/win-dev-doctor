"""Check that Pyright (Python type checker) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status

# The PyPI `pyright` wrapper downloads the npm package the first time it runs, so a first
# `pyright --version` can be slow; the timeout keeps that from holding up a whole scan.
_VERSION_TIMEOUT = 10


def _pyright_version(path: str) -> str | None:
    try:
        proc = subprocess.run(
            [path, "--version"],
            capture_output=True,
            text=True,
            timeout=_VERSION_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class PyrightCheck(BaseCheck):
    id = "pyright"
    name = "Pyright"
    category = "toolchain"
    description = "Check whether Pyright is on PATH and report its version."
    order = 65

    def run(self) -> CheckResult:
        path = shutil.which("pyright")
        if not path:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="pyright is not installed or not on PATH (skipped)",
                fix_hint=(
                    "Install it with `npm install -g pyright` or `pipx install pyright` "
                    "if you type-check Python."
                ),
            )

        version = _pyright_version(path)
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="pyright is on PATH but `pyright --version` could not be read",
                fix_hint=(
                    "Run `pyright --version` in a terminal to see the error. The PyPI wrapper needs network "
                    "access the first time it runs, to download Pyright."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"pyright is installed ({version})",
        )
