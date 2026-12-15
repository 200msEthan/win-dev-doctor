"""Property and fuzz tests for the `.wdd.toml` configuration parser."""

from __future__ import annotations

import random
import string
from pathlib import Path

import pytest

from win_dev_doctor.project_config import ProjectConfig, load_project_config


def _toml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _render_valid_toml(
    *,
    wrapped: bool,
    checks: list[str] | None,
    ignore: list[str] | None,
    dev_ports: list[int] | None,
    tool_versions: dict[str, str] | None,
) -> str:
    lines: list[str] = []
    if wrapped:
        lines.append("[wdd]")
    if checks is not None:
        lines.append("checks = [" + ", ".join(_toml_quote(c) for c in checks) + "]")
    if ignore is not None:
        lines.append("ignore = [" + ", ".join(_toml_quote(c) for c in ignore) + "]")
    if dev_ports is not None:
        lines.append("dev_ports = [" + ", ".join(str(p) for p in dev_ports) + "]")
    if tool_versions is not None:
        table = "[wdd.tool_versions]" if wrapped else "[tool_versions]"
        lines.append(table)
        for tool, ver in tool_versions.items():
            lines.append(f"{tool} = {_toml_quote(ver)}")
    return "\n".join(lines) + "\n"


def _isolate_no_global(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("WDD_CONFIG", str(tmp_path / "nonexistent-global.toml"))


def test_property_valid_configs_roundtrip_invariants(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Generated valid `.wdd.toml` files preserve normalization, dedup, and bounds invariants."""
    _isolate_no_global(monkeypatch, tmp_path)
    rng = random.Random(20261215)
    alphabet = ["path", "git", "docker", "wsl", "node", "python", "long_paths", "ssh"]
    tools = ["node", "python", "go", "rust", "java", "git"]

    for i in range(60):
        wrapped = rng.choice([True, False])
        checks = None
        if rng.random() < 0.7:
            raw_checks = [rng.choice(alphabet) for _ in range(rng.randint(0, 6))]
            checks = [
                (" " * rng.randint(0, 2))
                + (c.upper() if rng.random() < 0.5 else c)
                + (" " * rng.randint(0, 2))
                for c in raw_checks
            ]
        ignore = None
        if rng.random() < 0.7:
            raw_ignore = [rng.choice(alphabet) for _ in range(rng.randint(0, 5))]
            ignore = [
                (" " if rng.random() < 0.3 else "") + (c.upper() if rng.random() < 0.4 else c)
                for c in raw_ignore
            ]
        dev_ports = None
        if rng.random() < 0.7:
            dev_ports = [rng.randint(1, 65535) for _ in range(rng.randint(0, 8))]
        tool_versions = None
        if rng.random() < 0.7:
            tool_versions = {}
            for tool in rng.sample(tools, k=rng.randint(0, 4)):
                parts = [str(rng.randint(0, 99)) for _ in range(rng.randint(1, 3))]
                tool_versions[tool] = ".".join(parts)

        case_dir = tmp_path / f"valid_{i}"
        case_dir.mkdir()
        (case_dir / ".wdd.toml").write_text(
            _render_valid_toml(
                wrapped=wrapped,
                checks=checks,
                ignore=ignore,
                dev_ports=dev_ports,
                tool_versions=tool_versions,
            ),
            encoding="utf-8",
        )

        cfg = load_project_config(case_dir)
        assert isinstance(cfg, ProjectConfig)
        if checks is None:
            assert cfg.checks is None
        else:
            expected_checks = tuple(dict.fromkeys(c.strip().lower() for c in checks))
            assert cfg.checks == expected_checks
            assert len(cfg.checks) == len(set(cfg.checks))
        if ignore is None:
            assert cfg.ignore == frozenset()
        else:
            assert cfg.ignore == frozenset(c.strip().lower() for c in ignore)
        if dev_ports is None:
            assert cfg.dev_ports is None
        else:
            assert cfg.dev_ports == frozenset(dev_ports)
            assert all(1 <= p <= 65535 for p in cfg.dev_ports)
        assert cfg.tool_versions == (tool_versions or {})


@pytest.mark.parametrize(
    "toml_body",
    [
        "dev_ports = [0]\n",
        "dev_ports = [-1]\n",
        "dev_ports = [65536]\n",
        "dev_ports = [true]\n",
        "dev_ports = [false]\n",
        'dev_ports = ["3000"]\n',
        "dev_ports = [3000.5]\n",
        "dev_ports = 3000\n",
        'checks = [""]\n',
        'checks = ["   "]\n',
        "checks = [123]\n",
        'checks = "path"\n',
        'ignore = ["\t\n"]\n',
        "ignore = [true]\n",
        'ignore = "git"\n',
        'tool_versions = "20"\n',
        '[tool_versions]\nnode = "v20"\n',
        '[tool_versions]\nnode = "20."\n',
        '[tool_versions]\nnode = ".20"\n',
        '[tool_versions]\nnode = ""\n',
        '[tool_versions]\nnode = "20.1-rc1"\n',
        "[tool_versions]\nnode = 20\n",
        'wdd = "not-a-table"\n',
        "wdd = 42\n",
        "wdd = [1, 2, 3]\n",
    ],
)
def test_invalid_schema_values_raise_value_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, toml_body: str
) -> None:
    _isolate_no_global(monkeypatch, tmp_path)
    (tmp_path / ".wdd.toml").write_text(toml_body, encoding="utf-8")
    with pytest.raises(ValueError):
        load_project_config(tmp_path)


def test_fuzz_arbitrary_toml_and_bytes_never_crash_unhandled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Arbitrary malformed text and raw byte payloads only raise expected parse/decode errors."""
    _isolate_no_global(monkeypatch, tmp_path)
    rng = random.Random(987654321)
    chars = string.printable + "[]={}#,.\"'\\:\n\t\r\u00e9\u2603"

    for i in range(80):
        case_dir = tmp_path / f"fuzz_text_{i}"
        case_dir.mkdir()
        payload = "".join(rng.choice(chars) for _ in range(rng.randint(0, 180)))
        (case_dir / ".wdd.toml").write_text(payload, encoding="utf-8")
        try:
            cfg = load_project_config(case_dir)
            assert isinstance(cfg, ProjectConfig)
        except ValueError:
            pass

    for i in range(30):
        case_dir = tmp_path / f"fuzz_bytes_{i}"
        case_dir.mkdir()
        raw = bytes(rng.randint(0, 255) for _ in range(rng.randint(1, 128)))
        (case_dir / ".wdd.toml").write_bytes(raw)
        try:
            cfg = load_project_config(case_dir)
            assert isinstance(cfg, ProjectConfig)
        except (ValueError, UnicodeDecodeError):
            pass


def test_property_global_and_local_merge_precedence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`ignore` accumulates via union; local `checks`/`dev_ports`/`tool_versions` override global."""
    rng = random.Random(424242)
    ids = ["path", "git", "docker", "wsl", "ssh", "node"]

    for i in range(25):
        global_cfg = tmp_path / f"global_{i}.toml"
        local_dir = tmp_path / f"local_{i}"
        local_dir.mkdir()
        monkeypatch.setenv("WDD_CONFIG", str(global_cfg))

        g_checks = rng.sample(ids, k=rng.randint(1, 3)) if rng.random() < 0.7 else None
        l_checks = rng.sample(ids, k=rng.randint(1, 3)) if rng.random() < 0.5 else None
        g_ignore = rng.sample(ids, k=rng.randint(0, 3))
        l_ignore = rng.sample(ids, k=rng.randint(0, 3))
        g_ports = [rng.randint(1000, 9000) for _ in range(2)] if rng.random() < 0.6 else None
        l_ports = [rng.randint(1000, 9000) for _ in range(2)] if rng.random() < 0.5 else None
        g_versions = {"node": "20", "python": "3.11"}
        l_versions = {"node": "22"} if rng.random() < 0.6 else {}

        global_cfg.write_text(
            _render_valid_toml(
                wrapped=False,
                checks=g_checks,
                ignore=g_ignore,
                dev_ports=g_ports,
                tool_versions=g_versions,
            ),
            encoding="utf-8",
        )
        (local_dir / ".wdd.toml").write_text(
            _render_valid_toml(
                wrapped=False,
                checks=l_checks,
                ignore=l_ignore,
                dev_ports=l_ports,
                tool_versions=l_versions or None,
            ),
            encoding="utf-8",
        )

        merged = load_project_config(local_dir)
        expected_checks = (
            tuple(l_checks)
            if l_checks is not None
            else (tuple(g_checks) if g_checks is not None else None)
        )
        assert merged.checks == expected_checks
        assert merged.ignore == frozenset(g_ignore) | frozenset(l_ignore)
        expected_ports = (
            frozenset(l_ports)
            if l_ports is not None
            else (frozenset(g_ports) if g_ports is not None else None)
        )
        assert merged.dev_ports == expected_ports
        assert merged.tool_versions == {**g_versions, **l_versions}
