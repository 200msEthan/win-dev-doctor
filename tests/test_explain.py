"""Tests for `wdd explain <check-id>`."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from win_dev_doctor.cli import app

runner = CliRunner()


def test_explain_known_check() -> None:
    result = runner.invoke(app, ["explain", "path"])
    assert result.exit_code == 0
    assert "path" in result.stdout
    assert "Description:" in result.stdout
    assert "Why it matters:" in result.stdout
    assert "How to fix:" in result.stdout
    assert "wdd fix --path" in result.stdout


def test_explain_known_check_case_insensitive_and_json() -> None:
    result = runner.invoke(app, ["explain", "OLLAMA", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert data["id"] == "ollama"
    assert data["category"] == "ai"
    assert data["description"]
    assert data["why_it_matters"]
    assert data["how_to_fix"]


def test_explain_unknown_check_returns_exit_code_1() -> None:
    result = runner.invoke(app, ["explain", "nonexistent_check_xyz"])
    assert result.exit_code == 1
    assert "Unknown check ID" in result.stdout


def test_explain_unknown_check_suggests_close_match() -> None:
    result = runner.invoke(app, ["explain", "olama"])
    assert result.exit_code == 1
    assert "Did you mean" in result.stdout
    assert "ollama" in result.stdout
