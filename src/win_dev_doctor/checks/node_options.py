"""Check NODE_OPTIONS memory limit (--max-old-space-size) sanity."""

from __future__ import annotations

import os
import shlex
from collections.abc import Mapping

import psutil

from win_dev_doctor.models import BaseCheck, CheckResult, Status

_FLAG_NAMES = ("--max-old-space-size", "--max_old_space_size")


def get_physical_ram_mb() -> int | None:
    """Return total physical RAM in MiB, or None if unavailable."""
    try:
        total = int(psutil.virtual_memory().total)
        return total // (1024 * 1024) if total > 0 else None
    except Exception:
        return None


def _parse_positive_int(raw: str) -> int | None:
    stripped = raw.strip()
    if not stripped:
        return None
    try:
        value = int(stripped)
    except ValueError:
        return None
    return value if value > 0 else None


def parse_max_old_space_size(node_options: str) -> list[tuple[str, int | None]]:
    """Extract all (--max-old-space-size) entries as (raw_value, parsed_mb_or_none)."""
    try:
        tokens = shlex.split(node_options)
    except ValueError:
        tokens = node_options.split()

    entries: list[tuple[str, int | None]] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        matched_eq = False
        for flag in _FLAG_NAMES:
            prefix = f"{flag}="
            if token.startswith(prefix):
                raw_val = token[len(prefix) :]
                entries.append((raw_val, _parse_positive_int(raw_val)))
                matched_eq = True
                break
        if matched_eq:
            i += 1
            continue

        if token in _FLAG_NAMES:
            if i + 1 < len(tokens):
                raw_val = tokens[i + 1]
                entries.append((raw_val, _parse_positive_int(raw_val)))
                i += 2
            else:
                entries.append(("", None))
                i += 1
            continue

        i += 1

    return entries


def inspect_node_options(
    environ: Mapping[str, str] | None = None,
    physical_ram_mb: int | None = None,
) -> tuple[Status, str, list[str], str | None]:
    """Inspect NODE_OPTIONS for invalid or oversized --max-old-space-size values."""
    env = os.environ if environ is None else environ
    raw_options = env.get("NODE_OPTIONS", "").strip()
    if not raw_options:
        return (
            Status.INFO,
            "NODE_OPTIONS is not set",
            [],
            None,
        )

    entries = parse_max_old_space_size(raw_options)
    details = [f"NODE_OPTIONS = {raw_options}"]
    if physical_ram_mb is not None:
        details.append(f"Physical RAM: {physical_ram_mb} MB")

    if not entries:
        return (
            Status.OK,
            "NODE_OPTIONS is set without a --max-old-space-size override",
            details,
            None,
        )

    invalid = [raw for raw, parsed in entries if parsed is None]
    if invalid:
        bad_display = ", ".join(repr(v) for v in invalid)
        return (
            Status.WARN,
            f"NODE_OPTIONS has invalid --max-old-space-size value(s): {bad_display}",
            details + ["--max-old-space-size must be a positive integer in MB (e.g. 4096)."],
            "Fix NODE_OPTIONS to use a positive integer MB value, e.g. `--max-old-space-size=4096`.",
        )

    effective_mb = entries[-1][1]
    assert effective_mb is not None
    if physical_ram_mb is not None and effective_mb > physical_ram_mb:
        recommended_mb = max(512, (physical_ram_mb * 3) // 4)
        return (
            Status.WARN,
            f"NODE_OPTIONS --max-old-space-size={effective_mb} MB exceeds physical RAM "
            f"({physical_ram_mb} MB)",
            details
            + [
                f"Configured limit ({effective_mb} MB) is larger than installed RAM "
                f"({physical_ram_mb} MB), which can cause heavy paging or OOM crashes.",
            ],
            f"Lower --max-old-space-size to at most {recommended_mb} MB or unset NODE_OPTIONS.",
        )

    if physical_ram_mb is not None:
        summary = (
            f"NODE_OPTIONS --max-old-space-size={effective_mb} MB is within physical RAM "
            f"({physical_ram_mb} MB)"
        )
    else:
        summary = f"NODE_OPTIONS --max-old-space-size={effective_mb} MB is valid"
    return Status.OK, summary, details, None


class NodeOptionsCheck(BaseCheck):
    id = "node-options"
    name = "Node.js NODE_OPTIONS Memory Limit"
    category = "environment"
    description = "Verify NODE_OPTIONS --max-old-space-size is valid and does not exceed physical RAM."
    order = 17

    def run(self) -> CheckResult:
        status, summary, details, fix_hint = inspect_node_options(
            physical_ram_mb=get_physical_ram_mb(),
        )
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=status,
            summary=summary,
            details=details,
            fix_hint=fix_hint,
        )
