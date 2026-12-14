"""Tests for the atuin check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import atuin
from win_dev_doctor.models import Status

VERSION = "atuin 18.4.0"


def test_missing_atuin_is_information(monkeypatch) -> None:
    monkeypatch.setattr(atuin.shutil, "which", lambda binary: None)

    result = atuin.AtuinCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "Atuinsh.Atuin" in result.fix_hint


def test_installed_atuin_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(atuin.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(atuin, "_atuin_version", lambda: VERSION)

    result = atuin.AtuinCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(atuin.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(atuin, "_atuin_version", lambda: None)

    result = atuin.AtuinCheck().run()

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

    monkeypatch.setattr(atuin.subprocess, "run", run)

    assert atuin._atuin_version() == VERSION
    assert calls == [["atuin", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(atuin.subprocess, "run", lambda *args, **kwargs: Proc())

    assert atuin._atuin_version() is None


def test_version_is_none_when_atuin_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(atuin.subprocess, "run", fail)

    assert atuin._atuin_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="atuin", timeout=3)

    monkeypatch.setattr(atuin.subprocess, "run", hang)

    assert atuin._atuin_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "atuin" in {check.id for check in discover_checks()}
