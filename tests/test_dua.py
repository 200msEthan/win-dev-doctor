"""Tests for the dua / ncdu disk usage analyzer check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import dua
from win_dev_doctor.models import Status

VERSION = "dua 2.30.1"


def test_missing_dua_is_information(monkeypatch) -> None:
    monkeypatch.setattr(dua.shutil, "which", lambda binary: None)

    result = dua.DuaCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "dua" in result.fix_hint


def test_installed_dua_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        dua.shutil,
        "which",
        lambda binary: "/usr/bin/dua" if binary == "dua" else None,
    )
    monkeypatch.setattr(dua, "_dua_version", lambda binary="dua": VERSION)

    result = dua.DuaCheck().run()

    assert result.status is Status.OK
    assert "dua is installed" in result.summary
    assert VERSION in result.summary


def test_installed_ncdu_fallback_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        dua.shutil,
        "which",
        lambda binary: "/usr/bin/ncdu" if binary == "ncdu" else None,
    )
    monkeypatch.setattr(
        dua,
        "_dua_version",
        lambda binary="dua": "ncdu 2.7" if binary == "ncdu" else None,
    )

    result = dua.DuaCheck().run()

    assert result.status is Status.OK
    assert "ncdu is installed" in result.summary
    assert "ncdu 2.7" in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(dua.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(dua, "_dua_version", lambda binary="dua": None)

    result = dua.DuaCheck().run()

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

    monkeypatch.setattr(dua.subprocess, "run", run)

    assert dua._dua_version() == VERSION
    assert calls == [["dua", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(dua.subprocess, "run", lambda *args, **kwargs: Proc())

    assert dua._dua_version() is None


def test_version_is_none_when_binary_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(dua.subprocess, "run", fail)

    assert dua._dua_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="dua", timeout=3)

    monkeypatch.setattr(dua.subprocess, "run", hang)

    assert dua._dua_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "dua" in {check.id for check in discover_checks()}
