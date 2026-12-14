"""Tests for the typst check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import typst
from win_dev_doctor.models import Status

VERSION = "typst 0.13.1 (8ace67d9)"


def test_missing_typst_is_information(monkeypatch) -> None:
    monkeypatch.setattr(typst.shutil, "which", lambda binary: None)

    result = typst.TypstCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "Typst.Typst" in result.fix_hint


def test_installed_typst_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(typst.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(typst, "_typst_version", lambda: VERSION)

    result = typst.TypstCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(typst.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(typst, "_typst_version", lambda: None)

    result = typst.TypstCheck().run()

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

    monkeypatch.setattr(typst.subprocess, "run", run)

    assert typst._typst_version() == VERSION
    assert calls == [["typst", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(typst.subprocess, "run", lambda *args, **kwargs: Proc())

    assert typst._typst_version() is None


def test_version_is_none_when_typst_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(typst.subprocess, "run", fail)

    assert typst._typst_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="typst", timeout=3)

    monkeypatch.setattr(typst.subprocess, "run", hang)

    assert typst._typst_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "typst" in {check.id for check in discover_checks()}
