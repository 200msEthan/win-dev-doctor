"""Tests for the Ansible check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import ansible_tool
from win_dev_doctor.models import Status

VERSION = "ansible [core 2.17.1]"
ANSIBLE_PATH = "/usr/bin/ansible"


def test_missing_ansible_is_information(monkeypatch) -> None:
    monkeypatch.setattr(ansible_tool.shutil, "which", lambda binary: None)

    result = ansible_tool.AnsibleCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary
    assert "WSL" in result.fix_hint


def test_installed_ansible_reports_version(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(ansible_tool.shutil, "which", lambda binary: ANSIBLE_PATH)
    monkeypatch.setattr(ansible_tool, "_ansible_version", lambda path: calls.append(path) or VERSION)

    result = ansible_tool.AnsibleCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary
    assert calls == [ANSIBLE_PATH]


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(ansible_tool.shutil, "which", lambda binary: ANSIBLE_PATH)
    monkeypatch.setattr(ansible_tool, "_ansible_version", lambda path: None)

    result = ansible_tool.AnsibleCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary
    assert "WSL" in result.fix_hint


def test_version_reads_first_output_line(monkeypatch) -> None:
    calls = []

    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n  config file = None\n  python version = 3.12.3\n"
        stderr = ""

    def run(*args, **kwargs):
        calls.append(args[0])
        return Proc()

    monkeypatch.setattr(ansible_tool.subprocess, "run", run)

    assert ansible_tool._ansible_version(ANSIBLE_PATH) == VERSION
    assert calls == [[ANSIBLE_PATH, "--version"]]


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(ansible_tool.subprocess, "run", lambda *args, **kwargs: Proc())

    assert ansible_tool._ansible_version(ANSIBLE_PATH) is None


def test_version_is_none_when_ansible_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(ansible_tool.subprocess, "run", fail)

    assert ansible_tool._ansible_version(ANSIBLE_PATH) is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def hang(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="ansible", timeout=5)

    monkeypatch.setattr(ansible_tool.subprocess, "run", hang)

    assert ansible_tool._ansible_version(ANSIBLE_PATH) is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "ansible" in {check.id for check in discover_checks()}
