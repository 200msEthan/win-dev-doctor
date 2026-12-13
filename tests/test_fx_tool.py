"""Tests for the fx check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import fx_tool
from win_dev_doctor.models import Status

VERSION = "35.0.0"


def test_missing_fx_is_information(monkeypatch) -> None:
    monkeypatch.setattr(fx_tool.shutil, "which", lambda binary: None)

    result = fx_tool.FxToolCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "antonmedv.fx" in result.fix_hint


def test_installed_fx_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(fx_tool.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(fx_tool, "_fx_version", lambda: VERSION)

    result = fx_tool.FxToolCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(fx_tool.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(fx_tool, "_fx_version", lambda: None)

    result = fx_tool.FxToolCheck().run()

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

    monkeypatch.setattr(fx_tool.subprocess, "run", run)

    assert fx_tool._fx_version() == VERSION
    assert calls == [["fx", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(fx_tool.subprocess, "run", lambda *args, **kwargs: Proc())

    assert fx_tool._fx_version() is None


def test_version_is_none_when_fx_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(fx_tool.subprocess, "run", fail)

    assert fx_tool._fx_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="fx", timeout=3)

    monkeypatch.setattr(fx_tool.subprocess, "run", hang)

    assert fx_tool._fx_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "fx_tool" in {check.id for check in discover_checks()}
