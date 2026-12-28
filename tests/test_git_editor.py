"""Unit tests for the git core.editor check."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from win_dev_doctor.checks.git_editor import (
    GitEditorCheck,
    extract_editor_executable,
    resolve_editor_executable,
)
from win_dev_doctor.models import Status


def test_extract_editor_executable_parses_common_formats(tmp_path: Path) -> None:
    assert extract_editor_executable("code --wait") == "code"
    assert extract_editor_executable('"C:\\Program Files\\Notepad++\\notepad++.exe" -multiInst') == (
        "C:\\Program Files\\Notepad++\\notepad++.exe"
    )
    assert extract_editor_executable("'/usr/local/bin/nvim' -u NONE") == "/usr/local/bin/nvim"
    assert extract_editor_executable("   ") == ""

    spaced_file = tmp_path / "my editor.exe"
    spaced_file.write_text("bin", encoding="utf-8")
    assert extract_editor_executable(str(spaced_file)) == str(spaced_file)


def test_git_not_on_path_returns_info() -> None:
    with patch("win_dev_doctor.checks.git_editor.shutil.which", return_value=None):
        result = GitEditorCheck().run()
    assert result.status == Status.INFO
    assert "not in PATH" in result.summary


def test_unset_core_editor_returns_info() -> None:
    with (
        patch("win_dev_doctor.checks.git_editor.shutil.which", return_value="/usr/bin/git"),
        patch("win_dev_doctor.checks.git_editor._get_global_core_editor", return_value=None),
    ):
        result = GitEditorCheck().run()
    assert result.status == Status.INFO
    assert "not set" in result.summary


def test_installed_command_on_path_returns_ok() -> None:
    def fake_which(cmd: str) -> str | None:
        if cmd == "git":
            return "/usr/bin/git"
        if cmd == "code":
            return "/usr/bin/code"
        return None

    with (
        patch("win_dev_doctor.checks.git_editor.shutil.which", side_effect=fake_which),
        patch("win_dev_doctor.checks.git_editor._get_global_core_editor", return_value="code --wait"),
    ):
        result = GitEditorCheck().run()

    assert result.status == Status.OK
    assert "code" in result.summary
    assert any("/usr/bin/code" in d for d in result.details)


def test_existing_quoted_disk_path_returns_ok(tmp_path: Path) -> None:
    editor = tmp_path / "My Editor" / "editor.exe"
    editor.parent.mkdir(parents=True)
    editor.write_text("stub", encoding="utf-8")

    with (
        patch("win_dev_doctor.checks.git_editor.shutil.which", return_value="/usr/bin/git"),
        patch(
            "win_dev_doctor.checks.git_editor._get_global_core_editor",
            return_value=f'"{editor}" --wait',
        ),
    ):
        result = GitEditorCheck().run()

    assert result.status == Status.OK
    assert str(editor) in " ".join(result.details)


def test_missing_command_returns_warn() -> None:
    def fake_which(cmd: str) -> str | None:
        return "/usr/bin/git" if cmd == "git" else None

    with (
        patch("win_dev_doctor.checks.git_editor.shutil.which", side_effect=fake_which),
        patch(
            "win_dev_doctor.checks.git_editor._get_global_core_editor",
            return_value="nonexistent-editor --wait",
        ),
    ):
        result = GitEditorCheck().run()

    assert result.status == Status.WARN
    assert "nonexistent-editor" in result.summary
    assert result.fix_hint


def test_missing_absolute_path_returns_warn(tmp_path: Path) -> None:
    missing = tmp_path / "does-not-exist" / "editor.exe"
    assert resolve_editor_executable(str(missing)) is None

    with (
        patch(
            "win_dev_doctor.checks.git_editor.shutil.which",
            side_effect=lambda cmd: "/usr/bin/git" if cmd == "git" else None,
        ),
        patch(
            "win_dev_doctor.checks.git_editor._get_global_core_editor",
            return_value=f'"{missing}" --wait',
        ),
    ):
        result = GitEditorCheck().run()

    assert result.status == Status.WARN
    assert result.fix_hint
