"""Tests for the OpenCode / Goose AI coding CLI check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import opencode_goose
from win_dev_doctor.models import Status


def test_opencode_goose_absent(monkeypatch):
    monkeypatch.setattr(opencode_goose, "which_tool", lambda name: None)
    result = opencode_goose.OpenCodeGooseCheck().run()
    assert result.status == Status.INFO
    assert "neither" in result.summary.lower()


def test_opencode_only_ok(monkeypatch):
    monkeypatch.setattr(
        opencode_goose,
        "which_tool",
        lambda name: "C:/Tools/opencode.exe" if name == "opencode" else None,
    )
    monkeypatch.setattr(
        opencode_goose.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "0.4.2\n", ""),
    )
    result = opencode_goose.OpenCodeGooseCheck().run()
    assert result.status == Status.OK
    assert result.summary == "opencode 0.4.2"
    assert any("C:/Tools/opencode.exe" in d for d in result.details)


def test_goose_only_ok(monkeypatch):
    monkeypatch.setattr(
        opencode_goose,
        "which_tool",
        lambda name: "/usr/local/bin/goose" if name == "goose" else None,
    )
    monkeypatch.setattr(
        opencode_goose.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "goose 1.2.0\n", ""),
    )
    result = opencode_goose.OpenCodeGooseCheck().run()
    assert result.status == Status.OK
    assert result.summary == "goose 1.2.0"


def test_both_installed_ok(monkeypatch):
    paths = {"opencode": "/bin/opencode", "goose": "/bin/goose"}
    monkeypatch.setattr(opencode_goose, "which_tool", lambda name: paths.get(name))

    def fake_run(args, **kwargs):
        if args[0] == "/bin/opencode":
            return subprocess.CompletedProcess(args, 0, "opencode 0.4.2\n", "")
        return subprocess.CompletedProcess(args, 0, "1.2.0\n", "")

    monkeypatch.setattr(opencode_goose.subprocess, "run", fake_run)
    result = opencode_goose.OpenCodeGooseCheck().run()
    assert result.status == Status.OK
    assert result.summary == "opencode 0.4.2, goose 1.2.0"
    assert len(result.details) == 2


def test_version_failure_warns(monkeypatch):
    monkeypatch.setattr(
        opencode_goose,
        "which_tool",
        lambda name: "goose.exe" if name == "goose" else None,
    )

    def fake_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("goose.exe", 10)

    monkeypatch.setattr(opencode_goose.subprocess, "run", fake_timeout)
    result = opencode_goose.OpenCodeGooseCheck().run()
    assert result.status == Status.WARN
    assert "version unavailable" in result.summary
    assert result.fix_hint and "goose --version" in result.fix_hint
