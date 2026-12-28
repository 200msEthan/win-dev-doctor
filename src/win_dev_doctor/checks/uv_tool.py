"""Check uv availability, version, and its global tool directory on PATH."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from win_dev_doctor.models import BaseCheck, CheckResult, Status
from win_dev_doctor.path_norm import path_key
from win_dev_doctor.tool_lookup import search_directories


def _tool_bin_dir(executable: str) -> str | None:
    try:
        result = subprocess.run(
            [executable, "tool", "dir", "--bin"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None
    lines = result.stdout.strip().splitlines()
    if result.returncode != 0 or len(lines) != 1:
        return None
    directory = lines[0]
    if "\x00" in directory or not Path(directory).is_absolute():
        return None
    return directory


class UvCheck(BaseCheck):
    id = "uv"
    name = "uv"
    category = "toolchain"
    description = "Check uv availability, version, and its global tool directory on PATH."
    order = 52

    def run(self) -> CheckResult:
        executable = shutil.which("uv")
        if not executable:
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.INFO,
                "uv is not installed or not on PATH (skipped)",
                fix_hint="Install uv and add its executable to PATH before managing Python projects.",
            )

        try:
            result = subprocess.run(
                [executable, "--version"],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=3,
                check=False,
            )
            lines = (result.stdout.strip() or result.stderr.strip()).splitlines()
            if result.returncode == 0 and lines:
                return self._check_tool_path(executable, lines[0])
        except (OSError, subprocess.SubprocessError):
            pass

        return CheckResult(
            self.id,
            self.name,
            self.category,
            Status.WARN,
            "uv is on PATH but its version output could not be read",
            fix_hint="Run `uv --version` in a terminal to see the error.",
        )

    def _check_tool_path(self, executable: str, version: str) -> CheckResult:
        summary = f"uv is installed ({version})"
        directory = _tool_bin_dir(executable)
        if directory is None:
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.WARN,
                f"{summary}, but its global tool directory could not be determined",
                fix_hint="Run `uv tool dir --bin` in a terminal to see the error.",
            )
        target = path_key(directory)
        if not any(path_key(entry) == target for entry in search_directories()):
            return CheckResult(
                self.id,
                self.name,
                self.category,
                Status.WARN,
                f"{summary}, but its global tool directory is missing from PATH",
                details=[f"Global tool directory: {directory}"],
                fix_hint="Run `uv tool update-shell` and reopen the terminal, or add the directory to PATH.",
            )
        return CheckResult(
            self.id,
            self.name,
            self.category,
            Status.OK,
            summary,
            details=[f"Global tool directory is on PATH: {directory}"],
        )
