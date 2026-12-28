"""Unit tests for deterministic numeric port sorting in `wdd ports --json`."""

from __future__ import annotations

import json
from unittest.mock import patch

from typer.testing import CliRunner

from win_dev_doctor.checks.ports import PortEntry
from win_dev_doctor.cli import app

runner = CliRunner()


def test_ports_json_sorts_numerically_by_port_ascending() -> None:
    unsorted_entries = [
        PortEntry(port=8080, address="127.0.0.1", pid=300, process_name="node.exe", exe=None, cmdline=""),
        PortEntry(port=80, address="0.0.0.0", pid=100, process_name="nginx.exe", exe=None, cmdline=""),
        PortEntry(port=3000, address="127.0.0.1", pid=200, process_name="vite.exe", exe=None, cmdline=""),
        PortEntry(port=443, address="0.0.0.0", pid=150, process_name="caddy.exe", exe=None, cmdline=""),
    ]

    with patch("win_dev_doctor.cli.list_listening_ports", return_value=unsorted_entries):
        result = runner.invoke(app, ["ports", "--all", "--json"])

    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert [row["port"] for row in data] == [80, 443, 3000, 8080]


def test_ports_json_deterministic_tie_breaking_for_same_port() -> None:
    unsorted_entries = [
        PortEntry(port=3000, address="127.0.0.1", pid=400, process_name="node.exe", exe=None, cmdline=""),
        PortEntry(port=3000, address="0.0.0.0", pid=500, process_name="node.exe", exe=None, cmdline=""),
        PortEntry(port=3000, address="127.0.0.1", pid=200, process_name="node.exe", exe=None, cmdline=""),
    ]

    with patch("win_dev_doctor.cli.list_listening_ports", return_value=unsorted_entries):
        result = runner.invoke(app, ["ports", "--all", "--json"])

    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert [(row["port"], row["address"], row["pid"]) for row in data] == [
        (3000, "0.0.0.0", 500),
        (3000, "127.0.0.1", 200),
        (3000, "127.0.0.1", 400),
    ]


def test_ports_json_empty_returns_empty_list() -> None:
    with patch("win_dev_doctor.cli.list_listening_ports", return_value=[]):
        result = runner.invoke(app, ["ports", "--json"])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output) == []
