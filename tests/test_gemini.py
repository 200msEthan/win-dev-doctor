"""Tests for the Gemini CLI check."""

import subprocess

import pytest

from win_dev_doctor.checks import gemini
from win_dev_doctor.models import Status


@pytest.fixture
def settings(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_CLI_HOME", raising=False)
    monkeypatch.setattr(gemini.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(gemini, "which_tool", lambda name: "gemini.cmd")

    def run(args, **kwargs):
        assert args == ["gemini.cmd", "--version"]
        assert kwargs["timeout"] and kwargs["check"]
        return subprocess.CompletedProcess(args, 0, "0.9.0\n", "")

    monkeypatch.setattr(gemini.subprocess, "run", run)
    directory = tmp_path / ".gemini"
    directory.mkdir()
    return directory / "settings.json"


def test_absent(monkeypatch):
    monkeypatch.setattr(gemini, "which_tool", lambda name: None)
    assert gemini.GeminiCheck().run().status == Status.INFO


def test_settings_are_optional(settings):
    result = gemini.GeminiCheck().run()
    assert result.status == Status.OK
    assert result.summary == "Gemini CLI 0.9.0"
    assert "No optional" in result.details[0]


def test_comments_are_allowed(settings):
    settings.write_text('{\n  // theme\n  "url": "https://example.com" /* kept */\n}\n', encoding="utf-8")
    result = gemini.GeminiCheck().run()
    assert result.status == Status.OK
    assert "valid" in result.details[0]


@pytest.mark.parametrize(
    "content", [b"", b"[]", b"\xff", b'{"key": private_value}', b'{"key": "private_value",}']
)
def test_bad_settings_do_not_show_their_content(settings, content):
    settings.write_bytes(content)
    result = gemini.GeminiCheck().run()
    assert result.status == Status.WARN
    assert "settings.json" in result.details[0]
    assert "private_value" not in str(result.to_dict())


def test_error_position_counts_the_comments(settings):
    settings.write_text('/* one\ntwo */\n{ /* x */ "key": oops }', encoding="utf-8")
    assert "line 3, column 18" in gemini.GeminiCheck().run().details[0]


def test_gemini_cli_home_replaces_the_home_folder(settings, tmp_path, monkeypatch):
    settings.write_text("{", encoding="utf-8")
    monkeypatch.setenv("GEMINI_CLI_HOME", str(tmp_path / "other"))
    assert gemini.GeminiCheck().run().status == Status.OK


def test_settings_is_a_directory(settings):
    settings.mkdir()
    assert gemini.GeminiCheck().run().status == Status.WARN


def test_version_timeout(settings, monkeypatch):
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("gemini", 10)

    monkeypatch.setattr(gemini.subprocess, "run", timeout)
    result = gemini.GeminiCheck().run()
    assert result.status == Status.WARN
    assert "--version" in result.fix_hint
