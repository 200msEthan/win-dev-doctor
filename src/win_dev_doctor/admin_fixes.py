"""Elevation-aware fixes: Windows long paths and Defender dev-folder exclusions.

Every function is previewable. Nothing is written unless the caller explicitly applies a plan,
and registry or Defender changes are only applied when the process is already elevated. When it is
not, a copy-paste snippet for an elevated PowerShell is returned instead.
"""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from win_dev_doctor.checks import defender as defender_check

LONG_PATHS_KEY = r"SYSTEM\CurrentControlSet\Control\FileSystem"
LONG_PATHS_VALUE = "LongPathsEnabled"
LONG_PATHS_SNIPPET = (
    'New-ItemProperty -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\FileSystem" '
    '-Name "LongPathsEnabled" -Value 1 -PropertyType DWord -Force'
)

# Extra folders (relative to the user's home) that benefit from a Defender exclusion.
_EXTRA_DEFENDER_FOLDERS = (".gradle", ".nuget", ".cache/uv", "AppData/Local/uv/cache")


def _is_windows() -> bool:
    return sys.platform == "win32"


def is_elevated() -> bool:
    """Return True when the current process has administrator (or root) rights."""
    if sys.platform == "win32":
        try:
            import ctypes

            return bool(ctypes.windll.shell32.IsUserAnAdmin())  # type: ignore[attr-defined]
        except (AttributeError, OSError):
            return False
    return hasattr(os, "geteuid") and os.geteuid() == 0


@dataclass(slots=True)
class LongPathsPlan:
    current: int | None
    elevated: bool
    snippet: str = LONG_PATHS_SNIPPET
    error: str | None = None

    @property
    def has_changes(self) -> bool:
        return self.error is None and self.current != 1


def read_long_paths() -> int | None:
    """Return the current LongPathsEnabled value, or None if it is unset or unreadable."""
    if not _is_windows():
        return None
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, LONG_PATHS_KEY) as key:
            value, _ = winreg.QueryValueEx(key, LONG_PATHS_VALUE)
            return int(value)
    except OSError:
        return None


def plan_long_paths() -> LongPathsPlan:
    if not _is_windows():
        return LongPathsPlan(current=None, elevated=False, error="--long-paths is Windows-only")
    return LongPathsPlan(current=read_long_paths(), elevated=is_elevated())


def apply_long_paths() -> None:
    """Set LongPathsEnabled=1. Requires an elevated process on Windows."""
    if not _is_windows():
        raise OSError("LongPathsEnabled is Windows-only")
    import winreg

    with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, LONG_PATHS_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, LONG_PATHS_VALUE, 0, winreg.REG_DWORD, 1)


@dataclass(slots=True)
class DefenderPlan:
    missing: list[Path] = field(default_factory=list)
    elevated: bool = False
    error: str | None = None

    @property
    def has_changes(self) -> bool:
        return self.error is None and bool(self.missing)

    @property
    def commands(self) -> list[str]:
        return [defender_command(path) for path in self.missing]


def defender_command(path: Path | str) -> str:
    """Return the exact Add-MpPreference command for one folder (single quotes escaped)."""
    quoted = str(path).replace("'", "''")
    return f"Add-MpPreference -ExclusionPath '{quoted}'"


def candidate_defender_folders() -> list[Path]:
    """Existing dev folders under the user's home that should be excluded from Defender scans."""
    home = Path.home()
    folders = list(defender_check._dev_folders())
    folders.extend(home / name for name in _EXTRA_DEFENDER_FOLDERS if (home / name).is_dir())
    unique: dict[str, Path] = {}
    for folder in folders:
        unique.setdefault(str(folder).lower(), folder)
    return list(unique.values())


def plan_defender_exclusions() -> DefenderPlan:
    if not _is_windows():
        return DefenderPlan(error="--defender is Windows-only")
    elevated = is_elevated()
    exclusions, reason = defender_check._read_exclusions()
    if exclusions is None:
        if elevated:
            return DefenderPlan(elevated=True, error=reason)
        # Not elevated, so the list cannot be read: offer every candidate folder as a preview.
        return DefenderPlan(missing=candidate_defender_folders(), elevated=False)
    missing = [p for p in candidate_defender_folders() if not defender_check._is_excluded(p, exclusions)]
    return DefenderPlan(missing=missing, elevated=elevated)


def apply_defender_exclusions(plan: DefenderPlan) -> list[str]:
    """Run the planned Add-MpPreference commands. Returns the commands that were executed."""
    executed: list[str] = []
    for command in plan.commands:
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
            capture_output=True,
            timeout=30,
            check=True,
        )
        executed.append(command)
    return executed
