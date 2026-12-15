"""Tests for `wdd check --exclude` option."""

from __future__ import annotations

import json
from unittest.mock import patch

from typer.testing import CliRunner

from win_dev_doctor.cli import app
from win_dev_doctor.models import CheckResult, Status
from win_dev_doctor.project_config import ProjectConfig
from win_dev_doctor.registry import BaseCheck

runner = CliRunner()


def _make_check(check_id: str, check_category: str = "toolchain") -> BaseCheck:
    class _StubCheck(BaseCheck):
        id = check_id
        name = f"Check {check_id}"
        category = check_category

        def run(self) -> CheckResult:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.OK,
                summary="ok",
            )

    return _StubCheck()


def _run_check(args: list[str], *, config: ProjectConfig | None = None):
    stub_checks = [_make_check("path"), _make_check("git"), _make_check("docker")]

    def _fake_discover(selected=None, include_deep=False):
        if selected is None:
            return list(stub_checks)
        wanted = {item.strip().lower() for item in selected if item.strip()}
        return [chk for chk in stub_checks if chk.id.lower() in wanted]

    with (
        patch("win_dev_doctor.cli._project_settings", return_value=config or ProjectConfig()),
        patch("win_dev_doctor.cli.discover_checks", side_effect=_fake_discover),
    ):
        return runner.invoke(app, ["check", "--json", *args])


def test_exclude_single_check_id() -> None:
    res = _run_check(["--exclude", "docker"])
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["path", "git"]


def test_exclude_comma_separated_ids() -> None:
    res = _run_check(["--exclude", "path,docker"])
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["git"]


def test_exclude_repeated_option_and_short_flag() -> None:
    res = _run_check(["--exclude", "path", "-x", "git"])
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["docker"]


def test_exclude_is_case_insensitive_and_trims_whitespace() -> None:
    res = _run_check(["--exclude", " PATH , Git "])
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["docker"]


def test_exclude_combined_with_only() -> None:
    res = _run_check(["--only", "path,git", "--exclude", "git"])
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["path"]


def test_exclude_combines_with_project_config_ignore() -> None:
    res = _run_check(["--exclude", "git"], config=ProjectConfig(ignore=frozenset({"docker"})))
    assert res.exit_code == 0, res.output
    ids = [item["id"] for item in json.loads(res.output)]
    assert ids == ["path"]


def test_exclude_all_checks_exits_with_error() -> None:
    res = _run_check(["--exclude", "path,git,docker"])
    assert res.exit_code == 1
    assert "No matching checks found" in res.output
