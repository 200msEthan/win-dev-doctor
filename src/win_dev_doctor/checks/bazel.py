"""Check that Bazel / Bazelisk is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _bazel_version(binary: str = "bazel") -> str | None:
    try:
        proc = subprocess.run(
            [binary, "--version"],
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


class BazelCheck(BaseCheck):
    id = "bazel"
    name = "Bazel"
    category = "toolchain"
    description = "Check whether bazel or bazelisk is on PATH and report its version."
    order = 55

    def run(self) -> CheckResult:
        binary = next((name for name in ("bazel", "bazelisk") if shutil.which(name)), None)
        if binary is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="bazel / bazelisk is not installed or not on PATH (skipped)",
                fix_hint="Install Bazelisk with `winget install Bazel.Bazelisk`.",
            )

        version = _bazel_version(binary)
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary=f"{binary} is on PATH but `{binary} --version` could not be read",
                fix_hint=f"Run `{binary} --version` in a terminal to see the error, or reinstall Bazelisk.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"{binary} is installed ({version})",
        )
