"""Unit tests for `wdd clean --category <name>` filtering."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from win_dev_doctor.checks.caches import CacheTarget, filter_caches_by_category
from win_dev_doctor.cli import app

runner = CliRunner()


def _sample_caches(tmp_path: Path) -> list[CacheTarget]:
    return [
        CacheTarget(id="pip", name="pip cache", path=tmp_path / "pip", size_bytes=1024),
        CacheTarget(id="uv", name="uv cache", path=tmp_path / "uv", size_bytes=2048),
        CacheTarget(id="npm", name="npm cache", path=tmp_path / "npm", size_bytes=4096),
        CacheTarget(id="cargo", name="Cargo registry", path=tmp_path / "cargo", size_bytes=8192),
    ]


def test_filter_caches_by_category_matches_group_and_cache_id(tmp_path: Path) -> None:
    caches = _sample_caches(tmp_path)

    assert [c.id for c in filter_caches_by_category(caches, "python")] == ["pip", "uv"]
    assert [c.id for c in filter_caches_by_category(caches, "node")] == ["npm"]
    assert [c.id for c in filter_caches_by_category(caches, "rust")] == ["cargo"]
    assert [c.id for c in filter_caches_by_category(caches, "pip")] == ["pip"]
    assert [c.id for c in filter_caches_by_category(caches, "uv,cargo")] == ["uv", "cargo"]
    assert filter_caches_by_category(caches, "unknown") == []


def test_clean_cli_category_filters_json_output(tmp_path: Path) -> None:
    caches = _sample_caches(tmp_path)
    with patch("win_dev_doctor.cli.scan_caches", return_value=caches):
        result = runner.invoke(app, ["clean", "--category", "pip", "--json"])

    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert [row["id"] for row in data] == ["pip"]


def test_clean_cli_category_group_cleans_only_matching_caches(tmp_path: Path) -> None:
    caches = _sample_caches(tmp_path)
    cleaned_paths: list[Path] = []

    def fake_clean(path: Path, older_than_days: int | None = None) -> tuple[int, int]:
        cleaned_paths.append(path)
        return (512, 0)

    with (
        patch("win_dev_doctor.cli.scan_caches", return_value=caches),
        patch("win_dev_doctor.cli.clean_cache_dir", side_effect=fake_clean),
    ):
        result = runner.invoke(app, ["clean", "--category", "python", "--yes"])

    assert result.exit_code == 0, result.output
    assert cleaned_paths == [tmp_path / "pip", tmp_path / "uv"]


def test_clean_cli_unknown_category_reports_no_matching_caches(tmp_path: Path) -> None:
    caches = _sample_caches(tmp_path)
    with patch("win_dev_doctor.cli.scan_caches", return_value=caches):
        result = runner.invoke(app, ["clean", "--category", "nonexistent", "--dry-run"])

    assert result.exit_code == 0, result.output
    assert "No matching non-empty developer caches found" in result.output
