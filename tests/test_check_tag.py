"""Tests for `wdd check --tag` filtering."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from win_dev_doctor.cli import app
from win_dev_doctor.models import BaseCheck, CheckResult, Status, check_tags

runner = CliRunner()


class _DummyCheck(BaseCheck):
    def __init__(self, check_id: str, category: str = "toolchain", tags: tuple[str, ...] = ()) -> None:
        self.id = check_id
        self.name = check_id.upper()
        self.category = category
        self.tags = tags

    def run(self) -> CheckResult:
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary="ok",
        )


def test_check_tags_resolves_explicit_category_and_ecosystem():
    py = _DummyCheck("uv", category="toolchain")
    assert "python" in check_tags(py)
    assert "toolchain" in check_tags(py)

    custom = _DummyCheck("custom-tool", category="runtime", tags=("CustomTag", "CI"))
    assert check_tags(custom) == frozenset({"customtag", "ci", "runtime"})


def test_check_tag_filters_by_single_tag(monkeypatch):
    fake_checks = [
        _DummyCheck("uv", category="toolchain"),
        _DummyCheck("docker", category="runtime"),
        _DummyCheck("wsl", category="windows"),
    ]
    monkeypatch.setattr(
        "win_dev_doctor.cli.discover_checks",
        lambda selected, include_deep=False: list(fake_checks),
    )

    result = runner.invoke(app, ["check", "--tag", "python", "--json"])
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert [row["id"] for row in data] == ["uv"]


def test_check_tag_supports_comma_and_repeated_flags_with_exclude(monkeypatch):
    fake_checks = [
        _DummyCheck("uv", category="toolchain"),
        _DummyCheck("ruff", category="toolchain"),
        _DummyCheck("docker", category="runtime"),
        _DummyCheck("wsl", category="windows"),
    ]
    monkeypatch.setattr(
        "win_dev_doctor.cli.discover_checks",
        lambda selected, include_deep=False: list(fake_checks),
    )

    result = runner.invoke(
        app,
        ["check", "--tag", "python,wsl", "-t", "docker", "--exclude", "ruff", "--json"],
    )
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert [row["id"] for row in data] == ["uv", "docker", "wsl"]


def test_check_tag_unknown_exits_nonzero(monkeypatch):
    fake_checks = [_DummyCheck("uv", category="toolchain")]
    monkeypatch.setattr(
        "win_dev_doctor.cli.discover_checks",
        lambda selected, include_deep=False: list(fake_checks),
    )

    result = runner.invoke(app, ["check", "--tag", "nonexistent-tag"])
    assert result.exit_code == 1
    assert "No matching checks found" in result.output
