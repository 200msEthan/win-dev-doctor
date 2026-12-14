"""Tests for the chezmoi check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import chezmoi
from win_dev_doctor.models import Status

VERSION = "chezmoi version v2.61.0"


def test_missing_chezmoi_is_information(monkeypatch) -> None:
    monkeypatch.setattr(chezmoi.shutil, "which", lambda binary: None)

    result = chezmoi.ChezmoiCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "twpayne.chezmoi" in result.fix_hint


def test_installed_chezmoi_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(chezmoi.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(chezmoi, "_chezmoi_version", lambda: VERSION)

    result = chezmoi.ChezmoiCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(chezmoi.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(chezmoi, "_chezmoi_version", lambda: None)

    result = chezmoi.ChezmoiCheck().run()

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

    monkeypatch.setattr(chezmoi.subprocess, "run", run)

    assert chezmoi._chezmoi_version() == VERSION
    assert calls == [["chezmoi", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(chezmoi.subprocess, "run", lambda *args, **kwargs: Proc())

    assert chezmoi._chezmoi_version() is None


def test_version_is_none_when_chezmoi_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(chezmoi.subprocess, "run", fail)

    assert chezmoi._chezmoi_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="chezmoi", timeout=3)

    monkeypatch.setattr(chezmoi.subprocess, "run", hang)

    assert chezmoi._chezmoi_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "chezmoi" in {check.id for check in discover_checks()}
