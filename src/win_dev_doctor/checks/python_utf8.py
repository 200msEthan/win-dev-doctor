"""Check PYTHONUTF8 and PYTHONIOENCODING environment settings."""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping

from win_dev_doctor.models import BaseCheck, CheckResult, Status

_UTF8_ALIASES = {"utf-8", "utf8", "utf_8"}


def _is_utf8_encoding(io_encoding: str) -> bool:
    encoding = io_encoding.split(":", 1)[0].strip().lower()
    return encoding in _UTF8_ALIASES


def inspect_python_utf8_env(
    environ: Mapping[str, str] | None = None,
    platform: str | None = None,
) -> tuple[Status, str, list[str], str | None]:
    """Evaluate PYTHONUTF8 and PYTHONIOENCODING and return (status, summary, details, fix_hint)."""
    env = os.environ if environ is None else environ
    plat = sys.platform if platform is None else platform

    pythonutf8 = env.get("PYTHONUTF8", "").strip()
    io_encoding = env.get("PYTHONIOENCODING", "").strip()

    details: list[str] = [
        f"PYTHONUTF8 = {pythonutf8!r}" if pythonutf8 else "PYTHONUTF8 is unset",
        f"PYTHONIOENCODING = {io_encoding!r}" if io_encoding else "PYTHONIOENCODING is unset",
    ]

    warnings: list[str] = []
    if pythonutf8 and pythonutf8 not in ("0", "1"):
        warnings.append(f"PYTHONUTF8 has invalid value {pythonutf8!r} (expected '0' or '1')")
    if io_encoding and not _is_utf8_encoding(io_encoding):
        warnings.append(
            f"PYTHONIOENCODING is set to non-UTF-8 encoding {io_encoding!r}, "
            "which can break Unicode CLI output"
        )

    if plat != "win32":
        if warnings:
            return (
                Status.WARN,
                f"{len(warnings)} Python encoding env issue(s) found",
                details + warnings,
                "Set PYTHONUTF8=1 and unset or set PYTHONIOENCODING=utf-8.",
            )
        return (
            Status.INFO,
            "Non-Windows platform uses UTF-8 by default",
            details,
            None,
        )

    if pythonutf8 == "0":
        warnings.append("PYTHONUTF8=0 explicitly disables Python UTF-8 mode on Windows")

    if warnings:
        return (
            Status.WARN,
            warnings[0],
            details + warnings,
            "Enable UTF-8 mode with `setx PYTHONUTF8 1` and remove non-UTF-8 PYTHONIOENCODING overrides.",
        )

    if pythonutf8 == "1":
        summary = "Python UTF-8 mode enabled (PYTHONUTF8=1)"
        if io_encoding:
            summary += f"; PYTHONIOENCODING={io_encoding}"
        return Status.OK, summary, details, None

    if io_encoding:
        return (
            Status.INFO,
            "PYTHONIOENCODING uses UTF-8, but PYTHONUTF8=1 is not set",
            details
            + [
                "Without PYTHONUTF8=1, Python file I/O on Windows may still default to the "
                "legacy ANSI code page.",
            ],
            "Run `setx PYTHONUTF8 1` so Python defaults to UTF-8 for both stdio and file I/O.",
        )

    return (
        Status.INFO,
        "PYTHONUTF8 is not set; legacy Windows code pages may break Unicode CLI tools",
        details,
        "Run `setx PYTHONUTF8 1` (and open a new terminal) to enable Python UTF-8 mode globally.",
    )


class PythonUtf8Check(BaseCheck):
    id = "python-utf8"
    name = "Python UTF-8 Env Settings"
    category = "environment"
    description = (
        "Check PYTHONUTF8 and PYTHONIOENCODING settings to prevent legacy code page issues on Windows."
    )
    order = 16

    def run(self) -> CheckResult:
        status, summary, details, fix_hint = inspect_python_utf8_env()
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=status,
            summary=summary,
            details=details,
            fix_hint=fix_hint,
        )
