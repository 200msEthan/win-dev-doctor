"""Tests for `wdd setup --list` MCP client listing."""

from __future__ import annotations

from typer.testing import CliRunner

from win_dev_doctor.cli import app
from win_dev_doctor.mcp_setup import CLIENTS

runner = CliRunner()


def test_setup_list_shows_all_supported_clients(monkeypatch):
    monkeypatch.setattr(
        "win_dev_doctor.cli.registration_status",
        lambda cid: ("registered", f"/fake/{cid}.json") if cid == "cursor" else ("not registered", "missing"),
    )

    result = runner.invoke(app, ["setup", "--list"])
    assert result.exit_code == 0, result.output
    for cid in CLIENTS:
        assert cid in result.output
    assert "registered" in result.output
    assert "not registered" in result.output


def test_setup_list_short_flag_and_client_filter(monkeypatch):
    seen: list[str] = []

    def fake_status(cid: str) -> tuple[str, str]:
        seen.append(cid)
        return ("not registered", "/fake/cursor.json")

    monkeypatch.setattr("win_dev_doctor.cli.registration_status", fake_status)

    result = runner.invoke(app, ["setup", "-l", "--client", "cursor"])
    assert result.exit_code == 0, result.output
    assert seen == ["cursor"]
    assert "cursor" in result.output
    assert "Cursor" in result.output


def test_setup_list_exits_nonzero_on_config_error(monkeypatch):
    monkeypatch.setattr(
        "win_dev_doctor.cli.registration_status",
        lambda cid: ("error", "invalid JSON") if cid == "zed" else ("not registered", "missing"),
    )

    result = runner.invoke(app, ["setup", "--list"])
    assert result.exit_code == 1
    assert "error" in result.output
    assert "invalid JSON" in result.output


def test_setup_list_rejects_remove_flag():
    result = runner.invoke(app, ["setup", "--list", "--remove"])
    assert result.exit_code != 0
    assert "separately" in result.output.lower()
