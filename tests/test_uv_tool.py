"""Tests for the uv availability and version check."""

from __future__ import annotations

import os
import subprocess

import pytest

from win_dev_doctor.checks import uv_tool
from win_dev_doctor.models import Status
from win_dev_doctor.registry import discover_checks

EXECUTABLE = r"C:\Tools\uv.exe"
COMMAND = [EXECUTABLE, "--version"]
BIN_COMMAND = [EXECUTABLE, "tool", "dir", "--bin"]
VERSION = "uv 0.11.1"


def test_missing_executable_does_not_run_a_command(monkeypatch) -> None:
    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: None)
    monkeypatch.setattr(uv_tool.subprocess, "run", lambda *args, **kwargs: pytest.fail("unexpected process"))

    result = uv_tool.UvCheck().run()

    assert result.status is Status.INFO
    assert "PATH" in result.summary


@pytest.mark.parametrize("stdout, stderr", [(VERSION + "\nextra line", ""), ("", VERSION)])
def test_reports_version_from_resolved_executable(monkeypatch, tmp_path, stdout, stderr) -> None:
    def find(binary):
        assert binary == "uv"
        return EXECUTABLE

    def run(command, **kwargs):
        assert kwargs["timeout"] == 3
        if command == COMMAND:
            return subprocess.CompletedProcess(command, 0, stdout=stdout, stderr=stderr)
        assert command == BIN_COMMAND
        return subprocess.CompletedProcess(command, 0, stdout=str(tmp_path) + "\n", stderr="")

    monkeypatch.setattr(uv_tool.shutil, "which", find)
    monkeypatch.setattr(uv_tool.subprocess, "run", run)
    monkeypatch.setenv("PATH", str(tmp_path))

    result = uv_tool.UvCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary
    assert "extra line" not in result.summary


@pytest.mark.parametrize("returncode, output", [(1, "command failed"), (0, "  ")])
def test_unsuccessful_version_warns(monkeypatch, returncode, output) -> None:
    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: EXECUTABLE)
    monkeypatch.setattr(
        uv_tool.subprocess,
        "run",
        lambda command, **kwargs: subprocess.CompletedProcess(command, returncode, stdout=output, stderr=""),
    )

    assert uv_tool.UvCheck().run().status is Status.WARN


def test_timeout_warns(monkeypatch) -> None:
    def time_out(command, **kwargs):
        raise subprocess.TimeoutExpired(command, timeout=kwargs["timeout"])

    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: EXECUTABLE)
    monkeypatch.setattr(uv_tool.subprocess, "run", time_out)

    assert uv_tool.UvCheck().run().status is Status.WARN


@pytest.mark.parametrize("on_path", [True, False])
def test_global_tool_directory_is_checked(monkeypatch, tmp_path, on_path) -> None:
    bin_dir = tmp_path / "custom uv executables"
    path_entry = f'"{bin_dir}{os.sep}"' if on_path else str(bin_dir) + "-backup"
    monkeypatch.setenv("PATH", path_entry)
    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: EXECUTABLE)

    def run(command, **kwargs):
        assert kwargs["timeout"] == 3
        if command == COMMAND:
            return subprocess.CompletedProcess(command, 0, stdout=VERSION, stderr="")
        assert command == BIN_COMMAND
        return subprocess.CompletedProcess(command, 0, stdout=str(bin_dir) + "\n", stderr="")

    monkeypatch.setattr(uv_tool.subprocess, "run", run)
    result = uv_tool.UvCheck().run()

    assert result.status is (Status.OK if on_path else Status.WARN)
    assert VERSION in result.summary
    if on_path:
        assert "on PATH" in " ".join(result.details)
    else:
        assert "missing from PATH" in result.summary
        assert "uv tool update-shell" in result.fix_hint


@pytest.mark.parametrize("returncode, output", [(1, ""), (0, ""), (0, "relative/bin"), (0, "one\ntwo")])
def test_unavailable_tool_directory_is_reported(monkeypatch, returncode, output) -> None:
    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: EXECUTABLE)

    def run(command, **kwargs):
        if command == COMMAND:
            return subprocess.CompletedProcess(command, 0, stdout=VERSION, stderr="")
        assert command == BIN_COMMAND
        return subprocess.CompletedProcess(command, returncode, stdout=output, stderr="")

    monkeypatch.setattr(uv_tool.subprocess, "run", run)
    result = uv_tool.UvCheck().run()

    assert result.status is Status.WARN
    assert VERSION in result.summary
    assert "could not" in result.summary
    assert "uv tool dir --bin" in result.fix_hint


def test_tool_directory_timeout_is_reported(monkeypatch) -> None:
    monkeypatch.setattr(uv_tool.shutil, "which", lambda name: EXECUTABLE)

    def run(command, **kwargs):
        if command == COMMAND:
            return subprocess.CompletedProcess(command, 0, stdout=VERSION, stderr="")
        assert command == BIN_COMMAND
        raise subprocess.TimeoutExpired(command, timeout=kwargs["timeout"])

    monkeypatch.setattr(uv_tool.subprocess, "run", run)
    result = uv_tool.UvCheck().run()

    assert result.status is Status.WARN
    assert VERSION in result.summary
    assert "could not" in result.summary


def test_check_is_discoverable() -> None:
    assert [check.id for check in discover_checks(["uv"])] == ["uv"]
