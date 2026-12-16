"""Tests for --ascii mode in wdd check and watch table rendering."""

from __future__ import annotations

from rich.console import Console
from typer.testing import CliRunner

from win_dev_doctor import cli
from win_dev_doctor.models import CheckResult, Status

runner = CliRunner()


class _FakeCheck:
    def __init__(self, result: CheckResult) -> None:
        self.id = result.check_id
        self.name = result.name
        self.category = result.category
        self._result = result

    def run(self) -> CheckResult:
        return self._result


def test_to_ascii_replaces_common_symbols_and_emojis() -> None:
    raw = "✅ ok → next ⚠️ warn ❌ fail • item — note…"
    converted = cli._to_ascii(raw)
    assert converted.isascii()
    assert "[OK]" in converted
    assert "->" in converted
    assert "[WARN]" in converted
    assert "[FAIL]" in converted
    assert "..." in converted


def test_check_ascii_flag_emits_pure_ascii_output(monkeypatch) -> None:
    fake_checks = [
        _FakeCheck(CheckResult("ok_chk", "OK Check ✓", "toolchain", Status.OK, "All good ✅")),
        _FakeCheck(
            CheckResult(
                "warn_chk",
                "Warn Check ⚠",
                "windows",
                Status.WARN,
                "Path → needs cleanup",
                details=["• Entry A — stale"],
                fix_hint="Run wdd fix → clean",
            )
        ),
        _FakeCheck(CheckResult("fail_chk", "Fail Check ✗", "toolchain", Status.FAIL, "Broken ❌")),
    ]
    monkeypatch.setattr(cli, "discover_checks", lambda conflicts=None: fake_checks)

    result = runner.invoke(cli.app, ["check", "--ascii", "--no-color"])

    assert result.exit_code == 1
    assert result.output.isascii(), f"Non-ASCII characters found: {result.output!r}"
    assert "[OK]" in result.output
    assert "[WARN]" in result.output
    assert "[FAIL]" in result.output
    assert "->" in result.output


def test_build_watch_table_ascii_mode_uses_ascii_borders_and_arrow() -> None:
    results = [
        CheckResult("git", "Git", "toolchain", Status.WARN, "Needs config → fix"),
    ]
    table = cli.build_watch_table(
        results,
        {"git": Status.OK},
        frame=2,
        interval=5.0,
        ascii_mode=True,
    )
    buf = Console(record=True, width=100, color_system=None)
    buf.print(table)
    rendered = buf.export_text()
    assert rendered.isascii(), f"Non-ASCII characters found: {rendered!r}"
    assert "[WARN]" in rendered
    assert "OK -> WARN" in rendered
