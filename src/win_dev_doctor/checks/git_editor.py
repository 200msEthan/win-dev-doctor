"""Check that global git config core.editor points to an installed editor."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
from pathlib import Path

from win_dev_doctor.models import BaseCheck, CheckResult, Status
from win_dev_doctor.user_paths import git_environment


def _get_global_core_editor() -> str | None:
    try:
        proc = subprocess.run(
            ["git", "config", "--global", "--get", "core.editor"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
            env=git_environment(),
        )
        if proc.returncode == 0:
            value = proc.stdout.strip()
            return value or None
    except (OSError, subprocess.SubprocessError):
        return None
    return None


def extract_editor_executable(raw_command: str) -> str:
    """Extract the executable path or command name from a git core.editor string."""
    stripped = raw_command.strip()
    if not stripped:
        return ""

    # If the entire unquoted string is directly a file on disk (e.g. unquoted path with spaces).
    expanded_whole = os.path.expandvars(os.path.expanduser(stripped))
    if Path(expanded_whole).is_file():
        return stripped

    try:
        tokens = shlex.split(stripped, posix=False)
    except ValueError:
        tokens = stripped.split()

    if not tokens:
        return ""

    first = tokens[0]
    if len(first) >= 2 and first[0] == first[-1] and first[0] in ("'", '"'):
        first = first[1:-1]
    return first.strip()


def resolve_editor_executable(executable: str) -> str | None:
    """Resolve an editor executable on disk or PATH, returning its path if found."""
    if not executable:
        return None

    expanded = os.path.expandvars(os.path.expanduser(executable))
    looks_like_path = "/" in expanded or "\\" in expanded or (len(expanded) >= 2 and expanded[1] == ":")

    if looks_like_path:
        path = Path(expanded)
        if path.is_file():
            return str(path)
        if not path.suffix:
            for ext in (".exe", ".cmd", ".bat"):
                candidate = path.with_suffix(ext)
                if candidate.is_file():
                    return str(candidate)
        return shutil.which(expanded)

    return shutil.which(expanded)


class GitEditorCheck(BaseCheck):
    id = "git-editor"
    name = "Git Core Editor"
    category = "toolchain"
    description = "Verify that global git config core.editor points to an installed editor on PATH or disk."
    order = 44

    def run(self) -> CheckResult:
        if not shutil.which("git"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="git is not in PATH (skipped)",
                fix_hint="Install Git via `winget install Git.Git`.",
            )

        raw_editor = _get_global_core_editor()
        if not raw_editor:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Global git core.editor is not set (Git uses its default editor)",
            )

        executable = extract_editor_executable(raw_editor)
        resolved = resolve_editor_executable(executable)
        if resolved:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.OK,
                summary=f"git core.editor resolves to {executable}",
                details=[f"core.editor = {raw_editor}", f"Resolved executable: {resolved}"],
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.WARN,
            summary=f"git core.editor executable not found: {executable or raw_editor}",
            details=[
                f"core.editor = {raw_editor}",
                f"Executable '{executable or raw_editor}' was not found on PATH or disk.",
            ],
            fix_hint=(
                "Point core.editor to an installed editor, e.g. "
                '`git config --global core.editor "code --wait"`, '
                "or remove it with `git config --global --unset core.editor`."
            ),
        )
