"""Tests for `wdd fix --yes` / `--non-interactive` flag."""

from __future__ import annotations

from typer.testing import CliRunner

from win_dev_doctor.cli import app

runner = CliRunner()


def test_fix_non_interactive_passes_yes_true(monkeypatch):
    captured: dict[str, object] = {}

    def fake_run_fix_flow(*, dry_run: bool, yes: bool, fix_path: bool, fix_git: bool, output) -> None:
        captured.update(dry_run=dry_run, yes=yes, fix_path=fix_path, fix_git=fix_git)

    monkeypatch.setattr("win_dev_doctor.cli._run_fix_flow", fake_run_fix_flow)

    result = runner.invoke(app, ["fix", "--non-interactive"])
    assert result.exit_code == 0, result.output
    assert captured == {"dry_run": False, "yes": True, "fix_path": True, "fix_git": True}


def test_fix_yes_flag_passes_yes_true(monkeypatch):
    captured: dict[str, object] = {}

    def fake_run_fix_flow(*, dry_run: bool, yes: bool, fix_path: bool, fix_git: bool, output) -> None:
        captured.update(dry_run=dry_run, yes=yes, fix_path=fix_path, fix_git=fix_git)

    monkeypatch.setattr("win_dev_doctor.cli._run_fix_flow", fake_run_fix_flow)

    result = runner.invoke(app, ["fix", "--yes", "--no-git"])
    assert result.exit_code == 0, result.output
    assert captured == {"dry_run": False, "yes": True, "fix_path": True, "fix_git": False}


def test_fix_non_interactive_with_wslconfig(monkeypatch):
    captured: dict[str, object] = {}

    def fake_wslconfig(*, dry_run: bool, yes: bool, console) -> None:
        captured.update(dry_run=dry_run, yes=yes)

    monkeypatch.setattr("win_dev_doctor.cli._run_wslconfig_flow", fake_wslconfig)

    result = runner.invoke(app, ["fix", "--wslconfig", "--non-interactive"])
    assert result.exit_code == 0, result.output
    assert captured == {"dry_run": False, "yes": True}


def test_fix_rejects_non_interactive_with_interactive():
    result = runner.invoke(app, ["fix", "--non-interactive", "--interactive"])
    assert result.exit_code != 0
    assert "separately" in result.output.lower()
