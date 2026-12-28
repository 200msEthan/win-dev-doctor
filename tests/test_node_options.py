"""Unit tests for the NODE_OPTIONS memory limit check."""

from __future__ import annotations

from unittest.mock import patch

from win_dev_doctor.checks.node_options import (
    NodeOptionsCheck,
    inspect_node_options,
    parse_max_old_space_size,
)
from win_dev_doctor.models import Status


def test_parse_max_old_space_size_variants() -> None:
    assert parse_max_old_space_size("--max-old-space-size=4096") == [("4096", 4096)]
    assert parse_max_old_space_size("--max_old_space_size 8192") == [("8192", 8192)]
    assert parse_max_old_space_size("--trace-warnings --max-old-space-size=abc") == [("abc", None)]
    assert parse_max_old_space_size("--max-old-space-size=0") == [("0", None)]
    assert parse_max_old_space_size("--max-old-space-size=-512") == [("-512", None)]
    assert parse_max_old_space_size("--max-old-space-size") == [("", None)]


def test_unset_node_options_returns_info() -> None:
    status, summary, _details, fix_hint = inspect_node_options({}, physical_ram_mb=16384)
    assert status == Status.INFO
    assert "not set" in summary
    assert fix_hint is None


def test_node_options_without_memory_flag_returns_ok() -> None:
    status, summary, _details, fix_hint = inspect_node_options(
        {"NODE_OPTIONS": "--enable-source-maps"}, physical_ram_mb=16384
    )
    assert status == Status.OK
    assert "without" in summary
    assert fix_hint is None


def test_valid_memory_limit_within_ram_returns_ok() -> None:
    status, summary, _details, fix_hint = inspect_node_options(
        {"NODE_OPTIONS": "--max-old-space-size=4096"}, physical_ram_mb=16384
    )
    assert status == Status.OK
    assert "4096 MB" in summary
    assert "16384 MB" in summary
    assert fix_hint is None


def test_invalid_memory_limit_returns_warn() -> None:
    for bad in ("--max-old-space-size=4gb", "--max-old-space-size=0", "--max-old-space-size"):
        status, summary, _details, fix_hint = inspect_node_options(
            {"NODE_OPTIONS": bad}, physical_ram_mb=16384
        )
        assert status == Status.WARN, bad
        assert "invalid" in summary
        assert fix_hint


def test_memory_limit_exceeding_physical_ram_returns_warn() -> None:
    status, summary, _details, fix_hint = inspect_node_options(
        {"NODE_OPTIONS": "--max-old-space-size=32768"}, physical_ram_mb=16384
    )
    assert status == Status.WARN
    assert "exceeds physical RAM" in summary
    assert fix_hint and "12288 MB" in fix_hint


def test_check_run_uses_physical_ram_helper() -> None:
    with (
        patch.dict("os.environ", {"NODE_OPTIONS": "--max-old-space-size=4096"}, clear=True),
        patch("win_dev_doctor.checks.node_options.get_physical_ram_mb", return_value=8192),
    ):
        result = NodeOptionsCheck().run()
    assert result.check_id == "node-options"
    assert result.status == Status.OK
