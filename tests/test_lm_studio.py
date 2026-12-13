"""Tests for LmStudioCheck."""

from __future__ import annotations

from types import SimpleNamespace

from win_dev_doctor.checks import lm_studio as lm_studio_mod
from win_dev_doctor.checks.lm_studio import LmStudioCheck
from win_dev_doctor.models import Status


def test_lm_studio_not_found_and_not_listening(monkeypatch) -> None:
    monkeypatch.setattr(lm_studio_mod.shutil, "which", lambda _name: None)
    monkeypatch.setattr(lm_studio_mod, "_is_port_listening", lambda _port=1234: False)
    res = LmStudioCheck().run()
    assert res.status == Status.INFO
    assert "not found" in res.summary
    assert res.fix_hint


def test_lm_studio_server_listening_without_cli(monkeypatch) -> None:
    monkeypatch.setattr(lm_studio_mod.shutil, "which", lambda _name: None)
    monkeypatch.setattr(lm_studio_mod, "_is_port_listening", lambda _port=1234: True)
    res = LmStudioCheck().run()
    assert res.status == Status.OK
    assert "listening on :1234" in res.summary
    assert "lms CLI not on PATH" in res.summary


def test_lm_studio_found_and_listening(monkeypatch) -> None:
    monkeypatch.setattr(
        lm_studio_mod.shutil, "which", lambda _name: "C:\\Users\\dev\\.lmstudio\\bin\\lms.exe"
    )
    monkeypatch.setattr(
        lm_studio_mod.subprocess,
        "run",
        lambda *a, **kw: SimpleNamespace(stdout="lms 0.3.15\n", stderr=""),
    )
    monkeypatch.setattr(lm_studio_mod, "_is_port_listening", lambda _port=1234: True)
    res = LmStudioCheck().run()
    assert res.status == Status.OK
    assert "0.3.15" in res.summary
    assert "listening on :1234" in res.summary


def test_lm_studio_found_not_listening(monkeypatch) -> None:
    monkeypatch.setattr(
        lm_studio_mod.shutil, "which", lambda _name: "C:\\Users\\dev\\.lmstudio\\bin\\lms.exe"
    )
    monkeypatch.setattr(
        lm_studio_mod.subprocess,
        "run",
        lambda *a, **kw: SimpleNamespace(stdout="lms 0.3.15\n", stderr=""),
    )
    monkeypatch.setattr(lm_studio_mod, "_is_port_listening", lambda _port=1234: False)
    res = LmStudioCheck().run()
    assert res.status == Status.OK
    assert "not listening on :1234" in res.summary
