"""Tests for the ninja check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import ninja
from win_dev_doctor.models import Status

VERSION = "1.12.1"


def test_missing_ninja_is_information(monkeypatch) -> None:
    monkeypatch.setattr(ninja.shutil, "which", lambda binary: None)

    result = ninja.NinjaCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "Ninja-build.Ninja" in result.fix_hint


def test_installed_ninja_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(ninja.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(ninja, "_ninja_version", lambda: VERSION)

    result = ninja.NinjaCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(ninja.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(ninja, "_ninja_version", lambda: None)

    result = ninja.NinjaCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    calls = []

    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n"
        stderr = ""

    def run(*args, **kwargs):
        calls.append(args[0])
        return Proc()

    monkeypatch.setattr(ninja.subprocess, "run", run)

    assert ninja._ninja_version() == VERSION
    assert calls == [["ninja", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(ninja.subprocess, "run", lambda *args, **kwargs: Proc())

    assert ninja._ninja_version() is None


def test_version_is_none_when_ninja_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(ninja.subprocess, "run", fail)

    assert ninja._ninja_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="ninja", timeout=3)

    monkeypatch.setattr(ninja.subprocess, "run", hang)

    assert ninja._ninja_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "ninja" in {check.id for check in discover_checks()}
