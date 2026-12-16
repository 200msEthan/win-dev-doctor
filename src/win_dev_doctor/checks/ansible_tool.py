"""Check that the Ansible CLI is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status

# Ansible's control node does not run on native Windows, so the usual setup is inside WSL.
# This check only looks at PATH: it never runs a command inside a WSL distro, because that
# would start a stopped distro as a side effect (see `probe_wsl` in wsl.py).
_INSTALL_HINT = (
    "Ansible runs on Linux, so on Windows install it inside WSL "
    "(for example `pipx install --include-deps ansible` in your distro) if you automate servers with it."
)


def _ansible_version(path: str) -> str | None:
    try:
        proc = subprocess.run(
            [path, "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class AnsibleCheck(BaseCheck):
    id = "ansible"
    name = "Ansible"
    category = "toolchain"
    description = "Check whether ansible is on PATH and report its version."
    order = 66

    def run(self) -> CheckResult:
        path = shutil.which("ansible")
        if not path:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="ansible is not installed or not on PATH (skipped)",
                fix_hint=_INSTALL_HINT,
            )

        version = _ansible_version(path)
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="ansible is on PATH but `ansible --version` could not be read",
                fix_hint=(
                    "Run `ansible --version` in a terminal to see the error. "
                    "Ansible does not support native Windows as a control node; use it from WSL."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"ansible is installed ({version})",
        )
