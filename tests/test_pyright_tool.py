"""Tests for the Pyright check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import pyright_tool
from win_dev_doctor.models import Status, check_tags

VERSION = "pyright 1.1.390"
PYRIGHT_PATH = "C:/tools/pyright.cmd"


def test_missing_pyright_is_information(monkeypatch) -> None:
    monkeypatch.setattr(pyright_tool.shutil, "which", lambda binary: None)

    result = pyright_tool.PyrightCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "pyright" in result.fix_hint


def test_installed_pyright_reports_version(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(pyright_tool.shutil, "which", lambda binary: PYRIGHT_PATH)
    monkeypatch.setattr(pyright_tool, "_pyright_version", lambda path: calls.append(path) or VERSION)

    result = pyright_tool.PyrightCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary
    assert calls == [PYRIGHT_PATH]


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(pyright_tool.shutil, "which", lambda binary: PYRIGHT_PATH)
    monkeypatch.setattr(pyright_tool, "_pyright_version", lambda path: None)

    result = pyright_tool.PyrightCheck().run()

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

    monkeypatch.setattr(pyright_tool.subprocess, "run", run)

    assert pyright_tool._pyright_version(PYRIGHT_PATH) == VERSION
    assert calls == [([PYRIGHT_PATH, "--version"], pyright_tool._VERSION_TIMEOUT)]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(pyright_tool.subprocess, "run", lambda *args, **kwargs: Proc())

    assert pyright_tool._pyright_version(PYRIGHT_PATH) is None


def test_version_is_none_when_pyright_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(pyright_tool.subprocess, "run", fail)

    assert pyright_tool._pyright_version(PYRIGHT_PATH) is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="pyright", timeout=pyright_tool._VERSION_TIMEOUT)

    monkeypatch.setattr(pyright_tool.subprocess, "run", hang)

    assert pyright_tool._pyright_version(PYRIGHT_PATH) is None


def test_check_is_discovered_and_tagged_python() -> None:
    from win_dev_doctor.registry import discover_checks

    checks = {check.id: check for check in discover_checks()}
    assert "pyright" in checks
    assert "python" in check_tags(checks["pyright"])
