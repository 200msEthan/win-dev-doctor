"""Tests for the oha check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import oha
from win_dev_doctor.models import Status

VERSION = "oha 1.4.7"


def test_missing_oha_is_information(monkeypatch) -> None:
    monkeypatch.setattr(oha.shutil, "which", lambda binary: None)

    result = oha.OhaCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "hatoo.oha" in result.fix_hint


def test_installed_oha_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(oha.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(oha, "_oha_version", lambda: VERSION)

    result = oha.OhaCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(oha.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(oha, "_oha_version", lambda: None)

    result = oha.OhaCheck().run()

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

    monkeypatch.setattr(oha.subprocess, "run", run)

    assert oha._oha_version() == VERSION
    assert calls == [["oha", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(oha.subprocess, "run", lambda *args, **kwargs: Proc())

    assert oha._oha_version() is None


def test_version_is_none_when_oha_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(oha.subprocess, "run", fail)

    assert oha._oha_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="oha", timeout=3)

    monkeypatch.setattr(oha.subprocess, "run", hang)

    assert oha._oha_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "oha" in {check.id for check in discover_checks()}
