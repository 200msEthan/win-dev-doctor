"""Tests for elevation-aware fixes: Windows long paths and Defender exclusions."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from win_dev_doctor import admin_fixes
from win_dev_doctor.cli import app

runner = CliRunner()


def test_defender_command_escapes_single_quotes() -> None:
    assert admin_fixes.defender_command(Path("C:/Users/O'Brien/repos")).startswith(
        "Add-MpPreference -ExclusionPath 'C:"
    )
    assert "O''Brien" in admin_fixes.defender_command("C:/Users/O'Brien/repos")


def test_candidate_defender_folders_are_unique_and_existing(tmp_path, monkeypatch) -> None:
    (tmp_path / "repos").mkdir()
    (tmp_path / ".gradle").mkdir()
    monkeypatch.setattr(admin_fixes.Path, "home", lambda: tmp_path)
    folders = admin_fixes.candidate_defender_folders()
    assert tmp_path / "repos" in folders
    assert tmp_path / ".gradle" in folders
    assert len({str(f).lower() for f in folders}) == len(folders)


def test_long_paths_plan_is_windows_only(monkeypatch) -> None:
    monkeypatch.setattr(admin_fixes, "_is_windows", lambda: False)
    plan = admin_fixes.plan_long_paths()
    assert plan.error
    assert not plan.has_changes


def test_long_paths_plan_detects_change(monkeypatch) -> None:
    monkeypatch.setattr(admin_fixes, "_is_windows", lambda: True)
    monkeypatch.setattr(admin_fixes, "read_long_paths", lambda: 0)
    monkeypatch.setattr(admin_fixes, "is_elevated", lambda: False)
    plan = admin_fixes.plan_long_paths()
    assert plan.has_changes
    assert plan.current == 0
    assert "LongPathsEnabled" in plan.snippet


def test_defender_plan_lists_only_unexcluded_folders(tmp_path, monkeypatch) -> None:
    repos, code = tmp_path / "repos", tmp_path / "code"
    repos.mkdir()
    code.mkdir()
    monkeypatch.setattr(admin_fixes, "_is_windows", lambda: True)
    monkeypatch.setattr(admin_fixes, "is_elevated", lambda: True)
    monkeypatch.setattr(admin_fixes.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(admin_fixes.defender_check, "_read_exclusions", lambda: ([str(repos)], ""))
    plan = admin_fixes.plan_defender_exclusions()
    assert plan.missing == [code]
    assert plan.commands == [admin_fixes.defender_command(code)]


def test_defender_plan_reports_error_when_elevated_and_unreadable(monkeypatch) -> None:
    monkeypatch.setattr(admin_fixes, "_is_windows", lambda: True)
    monkeypatch.setattr(admin_fixes, "is_elevated", lambda: True)
    unreadable = lambda: (None, "Defender not running")  # noqa: E731
    monkeypatch.setattr(admin_fixes.defender_check, "_read_exclusions", unreadable)
    plan = admin_fixes.plan_defender_exclusions()
    assert plan.error == "Defender not running"
    assert not plan.has_changes


def test_apply_defender_runs_each_command(monkeypatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(admin_fixes.subprocess, "run", lambda cmd, **kw: calls.append(cmd))
    plan = admin_fixes.DefenderPlan(missing=[Path("C:/a"), Path("C:/b")], elevated=True)
    executed = admin_fixes.apply_defender_exclusions(plan)
    assert len(executed) == 2
    assert all(call[0] == "powershell" for call in calls)


def test_cli_long_paths_dry_run_prints_snippet(monkeypatch) -> None:
    plan = admin_fixes.LongPathsPlan(current=0, elevated=False)
    monkeypatch.setattr(admin_fixes, "plan_long_paths", lambda: plan)
    result = runner.invoke(app, ["fix", "--long-paths", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "Dry run" in result.output
    assert "LongPathsEnabled" in result.output


def test_cli_long_paths_requires_elevation(monkeypatch) -> None:
    plan = admin_fixes.LongPathsPlan(current=0, elevated=False)
    monkeypatch.setattr(admin_fixes, "plan_long_paths", lambda: plan)
    applied: list[bool] = []
    monkeypatch.setattr(admin_fixes, "apply_long_paths", lambda: applied.append(True))
    result = runner.invoke(app, ["fix", "--long-paths", "--yes"])
    assert result.exit_code == 1
    assert "Administrator rights are required" in result.output
    assert applied == []


def test_cli_long_paths_applies_when_elevated(monkeypatch) -> None:
    plan = admin_fixes.LongPathsPlan(current=0, elevated=True)
    monkeypatch.setattr(admin_fixes, "plan_long_paths", lambda: plan)
    applied: list[bool] = []
    monkeypatch.setattr(admin_fixes, "apply_long_paths", lambda: applied.append(True))
    result = runner.invoke(app, ["fix", "--long-paths", "--yes"])
    assert result.exit_code == 0, result.output
    assert applied == [True]


def test_cli_defender_dry_run_prints_commands(monkeypatch) -> None:
    plan = admin_fixes.DefenderPlan(missing=[Path("C:/repos")], elevated=False)
    monkeypatch.setattr(admin_fixes, "plan_defender_exclusions", lambda: plan)
    result = runner.invoke(app, ["fix", "--defender", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "Add-MpPreference" in result.output


def test_cli_defender_requires_elevation(monkeypatch) -> None:
    plan = admin_fixes.DefenderPlan(missing=[Path("C:/repos")], elevated=False)
    monkeypatch.setattr(admin_fixes, "plan_defender_exclusions", lambda: plan)
    ran: list[bool] = []
    monkeypatch.setattr(admin_fixes, "apply_defender_exclusions", lambda p: ran.append(True))
    result = runner.invoke(app, ["fix", "--defender", "--yes"])
    assert result.exit_code == 1
    assert ran == []


@pytest.mark.parametrize("extra", [["--rollback"], ["--wslconfig"], ["--interactive"]])
def test_cli_admin_flags_reject_other_fix_modes(extra) -> None:
    result = runner.invoke(app, ["fix", "--long-paths", *extra])
    assert result.exit_code == 2
