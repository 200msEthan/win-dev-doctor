"""Unit tests for the PYTHONUTF8 and PYTHONIOENCODING environment check."""

from __future__ import annotations

from unittest.mock import patch

from win_dev_doctor.checks.python_utf8 import PythonUtf8Check, inspect_python_utf8_env
from win_dev_doctor.models import Status


def test_windows_pythonutf8_enabled_returns_ok() -> None:
    status, summary, details, fix_hint = inspect_python_utf8_env(
        {"PYTHONUTF8": "1"}, platform="win32"
    )
    assert status == Status.OK
    assert "PYTHONUTF8=1" in summary
    assert fix_hint is None
    assert any("PYTHONUTF8" in d for d in details)


def test_windows_pythonutf8_unset_returns_info_with_hint() -> None:
    status, summary, _details, fix_hint = inspect_python_utf8_env({}, platform="win32")
    assert status == Status.INFO
    assert "PYTHONUTF8 is not set" in summary
    assert fix_hint and "setx PYTHONUTF8 1" in fix_hint


def test_windows_ioencoding_utf8_without_pythonutf8_returns_info() -> None:
    status, summary, _details, fix_hint = inspect_python_utf8_env(
        {"PYTHONIOENCODING": "utf-8:replace"}, platform="win32"
    )
    assert status == Status.INFO
    assert "PYTHONUTF8=1 is not set" in summary
    assert fix_hint and "setx PYTHONUTF8 1" in fix_hint


def test_windows_pythonutf8_zero_returns_warn() -> None:
    status, summary, _details, fix_hint = inspect_python_utf8_env(
        {"PYTHONUTF8": "0"}, platform="win32"
    )
    assert status == Status.WARN
    assert "PYTHONUTF8=0" in summary
    assert fix_hint


def test_windows_invalid_pythonutf8_value_returns_warn() -> None:
    status, summary, _details, fix_hint = inspect_python_utf8_env(
        {"PYTHONUTF8": "yes"}, platform="win32"
    )
    assert status == Status.WARN
    assert "invalid value" in summary
    assert fix_hint


def test_non_utf8_pythonioencoding_returns_warn_even_with_pythonutf8_one() -> None:
    status, summary, _details, fix_hint = inspect_python_utf8_env(
        {"PYTHONUTF8": "1", "PYTHONIOENCODING": "cp1252"}, platform="win32"
    )
    assert status == Status.WARN
    assert "cp1252" in summary
    assert fix_hint


def test_non_windows_default_returns_info_and_warns_on_bad_encoding() -> None:
    status, _summary, _details, _fix_hint = inspect_python_utf8_env({}, platform="linux")
    assert status == Status.INFO

    warn_status, _warn_summary, _warn_details, warn_hint = inspect_python_utf8_env(
        {"PYTHONIOENCODING": "ascii"}, platform="linux"
    )
    assert warn_status == Status.WARN
    assert warn_hint


def test_check_run_wraps_inspect_result() -> None:
    with patch.dict("os.environ", {"PYTHONUTF8": "1"}, clear=True), patch("sys.platform", "win32"):
        result = PythonUtf8Check().run()
    assert result.check_id == "python-utf8"
    assert result.status == Status.OK
