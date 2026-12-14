"""Tests for the mongosh check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import mongosh
from win_dev_doctor.models import Status

VERSION = "2.4.2"


def test_missing_mongosh_is_information(monkeypatch) -> None:
    monkeypatch.setattr(mongosh.shutil, "which", lambda binary: None)

    result = mongosh.MongoshCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "MongoDB.Shell" in result.fix_hint


def test_installed_mongosh_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(mongosh.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(mongosh, "_mongosh_version", lambda: VERSION)

    result = mongosh.MongoshCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(mongosh.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(mongosh, "_mongosh_version", lambda: None)

    result = mongosh.MongoshCheck().run()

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

    monkeypatch.setattr(mongosh.subprocess, "run", run)

    assert mongosh._mongosh_version() == VERSION
    assert calls == [["mongosh", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(mongosh.subprocess, "run", lambda *args, **kwargs: Proc())

    assert mongosh._mongosh_version() is None


def test_version_is_none_when_mongosh_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(mongosh.subprocess, "run", fail)

    assert mongosh._mongosh_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="mongosh", timeout=5)

    monkeypatch.setattr(mongosh.subprocess, "run", hang)

    assert mongosh._mongosh_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "mongosh" in {check.id for check in discover_checks()}
