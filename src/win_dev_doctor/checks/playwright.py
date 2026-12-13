"""Check whether Playwright is installed and its browser binaries exist in the cache."""

from __future__ import annotations

import importlib.metadata
import os
import shutil
import sys
from pathlib import Path

from win_dev_doctor.models import BaseCheck, CheckResult, Status

_BROWSER_PREFIXES = ("chromium", "firefox", "webkit")


def _detect_playwright_package() -> str | None:
    try:
        return importlib.metadata.version("playwright")
    except importlib.metadata.PackageNotFoundError:
        return None


def _get_cache_dir() -> Path:
    override = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "").strip()
    if override and override != "0":
        return Path(override)
    if sys.platform == "win32":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / "ms-playwright"
        return Path.home() / "AppData" / "Local" / "ms-playwright"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "ms-playwright"
    return Path.home() / ".cache" / "ms-playwright"


def _find_cached_browsers(cache_dir: Path) -> list[str]:
    if not cache_dir.is_dir():
        return []
    found: list[str] = []
    try:
        for entry in sorted(cache_dir.iterdir()):
            if entry.is_dir() and entry.name.lower().startswith(_BROWSER_PREFIXES):
                found.append(entry.name)
    except OSError:
        return []
    return found


class PlaywrightCheck(BaseCheck):
    id = "playwright"
    name = "Playwright Browsers"
    category = "toolchain"
    description = (
        "Check whether Playwright is installed and browser binaries exist in the Playwright cache."
    )

    def run(self) -> CheckResult:
        pkg_version = _detect_playwright_package()
        cli_path = shutil.which("playwright")

        if not pkg_version and not cli_path:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Playwright not detected (Python package and CLI absent)",
                fix_hint="Install Playwright with 'pip install playwright' or 'npm i -D playwright'.",
            )

        cache_dir = _get_cache_dir()
        browsers = _find_cached_browsers(cache_dir)

        details: list[str] = []
        if pkg_version:
            details.append(f"Python package: playwright {pkg_version}")
        if cli_path:
            details.append(f"CLI: {cli_path}")
        details.append(f"Cache dir: {cache_dir}")

        if not browsers:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary=f"Playwright detected, but no browser binaries found in {cache_dir}",
                details=details,
                fix_hint="Run 'playwright install' to download browser binaries.",
            )

        details.append(f"Browsers: {', '.join(browsers)}")
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"Playwright ready with {len(browsers)} cached browser(s): {', '.join(browsers)}",
            details=details,
        )
