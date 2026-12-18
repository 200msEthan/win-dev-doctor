"""Tests for `wdd profile export` and `wdd profile import`."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from win_dev_doctor.cli import app
from win_dev_doctor.project_config import ProjectConfig, load_project_config

runner = CliRunner()


def test_profile_export_writes_valid_wdd_toml(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "win_dev_doctor.cli.detect_tool_versions",
        lambda: {"git": "2.47.1", "python": "3.12.8"},
    )
    out_file = tmp_path / "team-profile.toml"

    result = runner.invoke(app, ["profile", "export", "--output", str(out_file), "--only", "path,git"])

    assert result.exit_code == 0, result.output
    assert "Exported profile" in result.stdout
    assert out_file.is_file()

    # Round-trip through load_project_config.
    (tmp_path / ".wdd.toml").write_text(out_file.read_text(encoding="utf-8"), encoding="utf-8")
    loaded = load_project_config(tmp_path)
    assert loaded.checks == ("path", "git")
    assert loaded.tool_versions == {"git": "2.47.1", "python": "3.12.8"}


def test_profile_export_refuses_overwrite_without_force(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("win_dev_doctor.cli.detect_tool_versions", lambda: {})
    target = tmp_path / ".wdd.toml"
    target.write_text("[wdd]\nchecks = [\"path\"]\n", encoding="utf-8")

    blocked = runner.invoke(app, ["profile", "export"])
    assert blocked.exit_code == 1
    assert "--force" in blocked.output

    forced = runner.invoke(app, ["profile", "export", "--only", "git", "--force"])
    assert forced.exit_code == 0, forced.output
    assert load_project_config(tmp_path).checks == ("git",)


def test_profile_import_validates_and_writes_config(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    shared = tmp_path / "shared.toml"
    shared.write_text(
        '[wdd]\nchecks = ["path", "git"]\nignore = ["wsl"]\ndev_ports = [3000, 8080]\n\n'
        '[wdd.tool_versions]\ngit = "2.47"\npython = "3.12"\n',
        encoding="utf-8",
    )

    result = runner.invoke(app, ["profile", "import", str(shared)])

    assert result.exit_code == 0, result.output
    assert "Imported profile" in result.stdout
    loaded = load_project_config(tmp_path)
    assert loaded == ProjectConfig(
        checks=("path", "git"),
        ignore=frozenset({"wsl"}),
        dev_ports=frozenset({3000, 8080}),
        tool_versions={"git": "2.47", "python": "3.12"},
    )


def test_profile_import_rejects_invalid_and_missing_files(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    missing = runner.invoke(app, ["profile", "import", str(tmp_path / "nope.toml")])
    assert missing.exit_code == 2
    assert "Profile file not found" in missing.output

    bad = tmp_path / "bad.toml"
    bad.write_text('[wdd]\n[wdd.tool_versions]\npython = "not-a-version"\n', encoding="utf-8")
    invalid = runner.invoke(app, ["profile", "import", str(bad)])
    assert invalid.exit_code == 2
    assert "tool_versions" in invalid.output
    assert not (tmp_path / ".wdd.toml").exists()
