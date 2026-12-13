"""Tests for PlaywrightCheck."""

from __future__ import annotations

from pathlib import Path

from win_dev_doctor.checks import playwright as pw_mod
from win_dev_doctor.checks.playwright import PlaywrightCheck
from win_dev_doctor.models import Status


def test_playwright_not_installed(monkeypatch) -> None:
    monkeypatch.setattr(pw_mod, "_detect_playwright_package", lambda: None)
    monkeypatch.setattr(pw_mod.shutil, "which", lambda _name: None)
    res = PlaywrightCheck().run()
    assert res.status == Status.INFO
    assert "not detected" in res.summary
    assert res.fix_hint


def test_playwright_installed_without_browsers(monkeypatch, tmp_path: Path) -> None:
    cache_dir = tmp_path / "ms-playwright"
    cache_dir.mkdir()
    monkeypatch.setattr(pw_mod, "_detect_playwright_package", lambda: "1.52.0")
    monkeypatch.setattr(pw_mod.shutil, "which", lambda _name: None)
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(cache_dir))

    res = PlaywrightCheck().run()
    assert res.status == Status.WARN
    assert "no browser binaries" in res.summary
    assert res.fix_hint and "playwright install" in res.fix_hint


def test_playwright_installed_with_cached_browsers(monkeypatch, tmp_path: Path) -> None:
    cache_dir = tmp_path / "ms-playwright"
    (cache_dir / "chromium-1169").mkdir(parents=True)
    (cache_dir / "firefox-1482").mkdir(parents=True)
    (cache_dir / "unrelated-dir").mkdir(parents=True)
    monkeypatch.setattr(pw_mod, "_detect_playwright_package", lambda: None)
    monkeypatch.setattr(pw_mod.shutil, "which", lambda _name: "/usr/bin/playwright")
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(cache_dir))

    res = PlaywrightCheck().run()
    assert res.status == Status.OK
    assert "chromium-1169" in res.summary
    assert "firefox-1482" in res.summary
    assert "unrelated-dir" not in res.summary


def test_playwright_missing_cache_dir(monkeypatch, tmp_path: Path) -> None:
    missing_dir = tmp_path / "does-not-exist"
    monkeypatch.setattr(pw_mod, "_detect_playwright_package", lambda: "1.52.0")
    monkeypatch.setattr(pw_mod.shutil, "which", lambda _name: None)
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(missing_dir))

    res = PlaywrightCheck().run()
    assert res.status == Status.WARN
    assert "no browser binaries" in res.summary
