"""Tests for the Aider CLI check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import aider
from win_dev_doctor.models import Status


def test_aider_absent(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: None)
    result = aider.AiderCheck().run()
    assert result.status == Status.INFO
    assert "not found" in result.summary.lower()


def test_aider_ok_stdout(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: "C:/Tools/aider.exe")

    def fake_run(args, **kwargs):
        assert args == ["C:/Tools/aider.exe", "--version"]
        assert kwargs["timeout"] and kwargs["check"]
        return subprocess.CompletedProcess(args, 0, "aider 0.82.0\n", "")

    monkeypatch.setattr(aider.subprocess, "run", fake_run)
    result = aider.AiderCheck().run()
    assert result.status == Status.OK
    assert result.summary == "aider 0.82.0"
    assert "C:/Tools/aider.exe" in result.details[0]


def test_aider_ok_stderr(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: "/usr/local/bin/aider")
    monkeypatch.setattr(
        aider.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "", "aider 0.82.1\n"),
    )
    result = aider.AiderCheck().run()
    assert result.status == Status.OK
    assert result.summary == "aider 0.82.1"


def test_aider_version_timeout(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: "aider.exe")

    def fake_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("aider.exe", 10)

    monkeypatch.setattr(aider.subprocess, "run", fake_timeout)
    result = aider.AiderCheck().run()
    assert result.status == Status.WARN
    assert result.fix_hint and "--version" in result.fix_hint


def test_aider_version_nonzero_exit(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: "aider.exe")

    def fake_error(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "aider.exe")

    monkeypatch.setattr(aider.subprocess, "run", fake_error)
    result = aider.AiderCheck().run()
    assert result.status == Status.WARN
    assert result.fix_hint and "--version" in result.fix_hint


def test_aider_version_empty_output(monkeypatch):
    monkeypatch.setattr(aider, "which_tool", lambda name: "aider.exe")
    monkeypatch.setattr(
        aider.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "   \n", ""),
    )
    result = aider.AiderCheck().run()
    assert result.status == Status.WARN
