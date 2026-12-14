"""Tests for the fastfetch / neofetch check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import fastfetch
from win_dev_doctor.models import Status

VERSION = "fastfetch 2.38.0 (x86_64)"


def test_missing_fastfetch_is_information(monkeypatch) -> None:
    monkeypatch.setattr(fastfetch.shutil, "which", lambda binary: None)

    result = fastfetch.FastfetchCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "Fastfetch-cli.Fastfetch" in result.fix_hint


def test_installed_fastfetch_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        fastfetch.shutil,
        "which",
        lambda binary: "/usr/bin/fastfetch" if binary == "fastfetch" else None,
    )
    monkeypatch.setattr(fastfetch, "_fastfetch_version", lambda binary="fastfetch": VERSION)

    result = fastfetch.FastfetchCheck().run()

    assert result.status is Status.OK
    assert "fastfetch is installed" in result.summary
    assert VERSION in result.summary


def test_installed_neofetch_fallback_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        fastfetch.shutil,
        "which",
        lambda binary: "/usr/bin/neofetch" if binary == "neofetch" else None,
    )
    monkeypatch.setattr(
        fastfetch,
        "_fastfetch_version",
        lambda binary="fastfetch": "Neofetch 7.1.0" if binary == "neofetch" else None,
    )

    result = fastfetch.FastfetchCheck().run()

    assert result.status is Status.OK
    assert "neofetch is installed" in result.summary
    assert "Neofetch 7.1.0" in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(fastfetch.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(fastfetch, "_fastfetch_version", lambda binary="fastfetch": None)

    result = fastfetch.FastfetchCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    calls = []

    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n"
        stderr = ""

    def run(*args, **kwargs):
        calls.append(args[0])
        return Proc()

    monkeypatch.setattr(fastfetch.subprocess, "run", run)

    assert fastfetch._fastfetch_version() == VERSION
    assert calls == [["fastfetch", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(fastfetch.subprocess, "run", lambda *args, **kwargs: Proc())

    assert fastfetch._fastfetch_version() is None


def test_version_is_none_when_binary_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(fastfetch.subprocess, "run", fail)

    assert fastfetch._fastfetch_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="fastfetch", timeout=3)

    monkeypatch.setattr(fastfetch.subprocess, "run", hang)

    assert fastfetch._fastfetch_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "fastfetch" in {check.id for check in discover_checks()}
