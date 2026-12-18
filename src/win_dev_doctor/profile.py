"""Export and import shareable `.wdd.toml` environment baseline profiles."""

from __future__ import annotations

import json
from pathlib import Path

from win_dev_doctor.checks.dev_tools import _TOOL_VERSION, TOOL_SPECS, probe_tool
from win_dev_doctor.project_config import ProjectConfig, _read_table, _validated


def detect_tool_versions() -> dict[str, str]:
    """Probe installed core developer tools and extract numeric version strings."""
    versions: dict[str, str] = {}
    for name, cmd in TOOL_SPECS:
        probe = probe_tool(name, cmd)
        if not probe.version:
            continue
        match = _TOOL_VERSION.search(probe.version)
        if match:
            versions[name] = match.group(1)
    return versions


def render_profile_toml(config: ProjectConfig) -> str:
    """Serialize a `ProjectConfig` into a valid `.wdd.toml` document."""
    lines = [
        "# win-dev-doctor environment profile",
        "[wdd]",
    ]
    if config.checks is not None:
        checks_literal = ", ".join(json.dumps(check_id) for check_id in config.checks)
        lines.append(f"checks = [{checks_literal}]")
    if config.ignore:
        ignore_literal = ", ".join(json.dumps(check_id) for check_id in sorted(config.ignore))
        lines.append(f"ignore = [{ignore_literal}]")
    if config.dev_ports is not None:
        ports_literal = ", ".join(str(port) for port in sorted(config.dev_ports))
        lines.append(f"dev_ports = [{ports_literal}]")
    if config.tool_versions:
        lines.append("")
        lines.append("[wdd.tool_versions]")
        for tool_name, version in sorted(config.tool_versions.items()):
            lines.append(f"{json.dumps(tool_name)} = {json.dumps(version)}")
    return "\n".join(lines) + "\n"


def load_profile_file(path: Path) -> ProjectConfig:
    """Read and validate a `.wdd.toml` profile file."""
    if not path.is_file():
        raise ValueError(f"Profile file not found: {path}")
    try:
        table = _read_table(path)
    except Exception as exc:
        raise ValueError(f"Cannot read profile {path}: {exc}") from exc
    return _validated(table)
