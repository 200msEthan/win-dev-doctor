"""Tests for `wdd clean --dry-run` per-category size breakdown."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from win_dev_doctor.checks.caches import CacheTarget, cache_category, summarize_caches_by_category
from win_dev_doctor.cli import app

runner = CliRunner()


def test_cache_category_and_summary_order():
    caches = [
        CacheTarget(id="pip", name="pip cache", path=Path("/tmp/pip"), size_bytes=300),
        CacheTarget(id="uv", name="uv cache", path=Path("/tmp/uv"), size_bytes=200),
        CacheTarget(id="npm", name="npm cache", path=Path("/tmp/npm"), size_bytes=1000),
        CacheTarget(id="custom", name="Custom cache", path=Path("/tmp/custom"), size_bytes=100),
    ]
    assert cache_category("pip") == "Python"
    assert cache_category("npm") == "Node.js"
    assert cache_category("custom") == "Other"

    summary = summarize_caches_by_category(caches)
    assert summary == [
        ("Node.js", 1, 1000),
        ("Python", 2, 500),
        ("Other", 1, 100),
    ]


def test_clean_dry_run_shows_category_breakdown_and_does_not_delete(monkeypatch):
    caches = [
        CacheTarget(id="npm", name="npm cache", path=Path("/tmp/npm"), size_bytes=3 * 1024 * 1024),
        CacheTarget(id="pip", name="pip cache", path=Path("/tmp/pip"), size_bytes=1 * 1024 * 1024),
        CacheTarget(id="uv", name="uv cache", path=Path("/tmp/uv"), size_bytes=1 * 1024 * 1024),
    ]
    deleted: list[Path] = []

    monkeypatch.setattr("win_dev_doctor.cli.scan_caches", lambda older_than_days=None: caches)
    monkeypatch.setattr(
        "win_dev_doctor.cli.clean_cache_dir",
        lambda path, older_than_days=None: (deleted.append(path) or 0, 0),
    )

    result = runner.invoke(app, ["clean", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "Size Breakdown by Category" in result.output
    assert "Node.js" in result.output
    assert "Python" in result.output
    assert "60.0%" in result.output
    assert "40.0%" in result.output
    assert "Dry run" in result.output
    assert deleted == []
