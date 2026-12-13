"""Tests for the Bazel / Bazelisk check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import bazel
from win_dev_doctor.models import Status

VERSION = "bazel 7.4.1"


def test_missing_bazel_is_information(monkeypatch) -> None:
    monkeypatch.setattr(bazel.shutil, "which", lambda binary: None)

    result = bazel.BazelCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "Bazel.Bazelisk" in result.fix_hint


def test_installed_bazel_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        bazel.shutil, "which", lambda binary: "/usr/bin/bazel" if binary == "bazel" else None
    )
    monkeypatch.setattr(bazel, "_bazel_version", lambda binary="bazel": VERSION)

    result = bazel.BazelCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_falls_back_to_bazelisk(monkeypatch) -> None:
    monkeypatch.setattr(
        bazel.shutil,
        "which",
        lambda binary: "/usr/bin/bazelisk" if binary == "bazelisk" else None,
    )
    monkeypatch.setattr(bazel, "_bazel_version", lambda binary="bazel": f"{binary} 1.25.0")

    result = bazel.BazelCheck().run()

    assert result.status is Status.OK
    assert "bazelisk" in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(bazel.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(bazel, "_bazel_version", lambda binary="bazel": None)

    result = bazel.BazelCheck().run()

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

    monkeypatch.setattr(bazel.subprocess, "run", run)

    assert bazel._bazel_version() == VERSION
    assert calls == [["bazel", "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(bazel.subprocess, "run", lambda *args, **kwargs: Proc())

    assert bazel._bazel_version() is None


def test_version_is_none_when_bazel_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(bazel.subprocess, "run", fail)

    assert bazel._bazel_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="bazel", timeout=5)

    monkeypatch.setattr(bazel.subprocess, "run", hang)

    assert bazel._bazel_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "bazel" in {check.id for check in discover_checks()}
