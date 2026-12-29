"""Tests for the Cursor CLI check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import cursor
from win_dev_doctor.models import Status


def test_cursor_absent(monkeypatch):
    monkeypatch.setattr(cursor, "which_tool", lambda name: None)
    result = cursor.CursorCheck().run()
    assert result.status == Status.INFO
    assert "not found" in result.summary.lower()


def test_cursor_ok_multiline_version(monkeypatch):
    exe = "C:/Users/dev/AppData/Local/Programs/cursor/resources/app/bin/cursor.cmd"
    monkeypatch.setattr(cursor, "which_tool", lambda name: exe)

    def fake_run(args, **kwargs):
        assert args == [exe, "--version"]
        assert kwargs["timeout"] and kwargs["check"]
        return subprocess.CompletedProcess(args, 0, "0.49.6\nabcdef123456\nx64\n", "")

    monkeypatch.setattr(cursor.subprocess, "run", fake_run)
    result = cursor.CursorCheck().run()
    assert result.status == Status.OK
    assert result.summary == "Cursor 0.49.6"
    assert "cursor.cmd" in result.details[0]


def test_cursor_ok_prefixed_version(monkeypatch):
    monkeypatch.setattr(cursor, "which_tool", lambda name: "/usr/local/bin/cursor")
    monkeypatch.setattr(
        cursor.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "Cursor 0.50.0\n", ""),
    )
    result = cursor.CursorCheck().run()
    assert result.status == Status.OK
    assert result.summary == "Cursor 0.50.0"


def test_cursor_version_timeout(monkeypatch):
    monkeypatch.setattr(cursor, "which_tool", lambda name: "cursor.cmd")

    def fake_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("cursor.cmd", 10)

    monkeypatch.setattr(cursor.subprocess, "run", fake_timeout)
    result = cursor.CursorCheck().run()
    assert result.status == Status.WARN
    assert result.fix_hint and "--version" in result.fix_hint


def test_cursor_version_nonzero_exit(monkeypatch):
    monkeypatch.setattr(cursor, "which_tool", lambda name: "cursor.cmd")

    def fake_err(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "cursor.cmd")

    monkeypatch.setattr(cursor.subprocess, "run", fake_err)
    result = cursor.CursorCheck().run()
    assert result.status == Status.WARN


def test_cursor_version_empty_output(monkeypatch):
    monkeypatch.setattr(cursor, "which_tool", lambda name: "cursor.cmd")
    monkeypatch.setattr(
        cursor.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "\n", ""),
    )
    result = cursor.CursorCheck().run()
    assert result.status == Status.WARN
