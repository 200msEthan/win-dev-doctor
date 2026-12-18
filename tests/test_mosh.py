"""Tests for the mosh check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import mosh
from win_dev_doctor.models import Status

VERSION = "mosh 1.4.0 [build mosh 1.4.0]"
MOSH_PATH = "/usr/bin/mosh"


def test_missing_mosh_is_information(monkeypatch) -> None:
    monkeypatch.setattr(mosh.shutil, "which", lambda binary: None)

    result = mosh.MoshCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "WSL" in result.fix_hint


def test_installed_mosh_reports_version(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(mosh.shutil, "which", lambda binary: MOSH_PATH)
    monkeypatch.setattr(mosh, "_mosh_version", lambda path: calls.append(path) or VERSION)

    result = mosh.MoshCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary
    assert calls == [MOSH_PATH]


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(mosh.shutil, "which", lambda binary: MOSH_PATH)
    monkeypatch.setattr(mosh, "_mosh_version", lambda path: None)

    result = mosh.MoshCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    calls = []

    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n"
        stderr = ""

    def run(*args, **kwargs):
        calls.append((args[0], kwargs["timeout"]))
        return Proc()

    monkeypatch.setattr(mosh.subprocess, "run", run)

    assert mosh._mosh_version(MOSH_PATH) == VERSION
    assert calls == [([MOSH_PATH, "--version"], 3)]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(mosh.subprocess, "run", lambda *args, **kwargs: Proc())

    assert mosh._mosh_version(MOSH_PATH) is None


def test_version_is_none_when_mosh_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(mosh.subprocess, "run", fail)

    assert mosh._mosh_version(MOSH_PATH) is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="mosh", timeout=3)

    monkeypatch.setattr(mosh.subprocess, "run", hang)

    assert mosh._mosh_version(MOSH_PATH) is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "mosh" in {check.id for check in discover_checks()}
