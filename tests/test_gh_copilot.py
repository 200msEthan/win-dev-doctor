"""Tests for the GitHub Copilot CLI check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import gh_copilot
from win_dev_doctor.models import Status

GH_PATH = "C:/Program Files/GitHub CLI/gh.exe"
VERSION = "version 1.0.5 (2024-09-12)"


def test_missing_gh_is_information(monkeypatch) -> None:
    monkeypatch.setattr(gh_copilot.shutil, "which", lambda binary: None)

    result = gh_copilot.GhCopilotCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "gh-copilot" in result.fix_hint


def test_available_copilot_reports_version(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(gh_copilot.shutil, "which", lambda binary: GH_PATH)
    monkeypatch.setattr(gh_copilot, "_copilot_version", lambda gh: calls.append(gh) or (True, VERSION))

    result = gh_copilot.GhCopilotCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary
    assert calls == [GH_PATH]


def test_missing_extension_is_information(monkeypatch) -> None:
    message = 'unknown command "copilot" for "gh"'
    monkeypatch.setattr(gh_copilot.shutil, "which", lambda binary: GH_PATH)
    monkeypatch.setattr(gh_copilot, "_copilot_version", lambda gh: (False, message))

    result = gh_copilot.GhCopilotCheck().run()

    assert result.status is Status.INFO
    assert "not available" in result.summary
    assert result.details == [message]
    assert "gh extension install github/gh-copilot" in result.fix_hint


def test_unrunnable_copilot_warns(monkeypatch) -> None:
    monkeypatch.setattr(gh_copilot.shutil, "which", lambda binary: GH_PATH)
    monkeypatch.setattr(gh_copilot, "_copilot_version", lambda gh: None)

    result = gh_copilot.GhCopilotCheck().run()

    assert result.status is Status.WARN
    assert "could not be run" in result.summary


def test_version_runs_gh_copilot_without_stdin(monkeypatch) -> None:
    calls = []

    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nhttps://github.com/github/gh-copilot/releases/tag/v1.0.5\n"
        stderr = ""

    def run(*args, **kwargs):
        calls.append((args[0], kwargs["stdin"], kwargs["timeout"]))
        return Proc()

    monkeypatch.setattr(gh_copilot.subprocess, "run", run)

    assert gh_copilot._copilot_version(GH_PATH) == (True, VERSION)
    assert calls == [([GH_PATH, "copilot", "--version"], subprocess.DEVNULL, 5)]


def test_version_reports_failure_with_its_message(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = 'unknown command "copilot" for "gh"\n'

    monkeypatch.setattr(gh_copilot.subprocess, "run", lambda *args, **kwargs: Proc())

    assert gh_copilot._copilot_version(GH_PATH) == (False, 'unknown command "copilot" for "gh"')


def test_version_is_none_when_gh_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(gh_copilot.subprocess, "run", fail)

    assert gh_copilot._copilot_version(GH_PATH) is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="gh copilot", timeout=5)

    monkeypatch.setattr(gh_copilot.subprocess, "run", hang)

    assert gh_copilot._copilot_version(GH_PATH) is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "gh_copilot" in {check.id for check in discover_checks()}
