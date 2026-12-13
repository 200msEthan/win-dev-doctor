"""Check LM Studio CLI availability and whether its local server port (1234) is listening."""

from __future__ import annotations

import shutil
import socket
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _is_port_listening(port: int = 1234) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.4):
            return True
    except OSError:
        return False


class LmStudioCheck(BaseCheck):
    id = "lm_studio"
    name = "LM Studio Local AI"
    category = "ai"
    description = (
        "Check whether the LM Studio CLI (lms) is on PATH and its local server port (1234) "
        "is listening."
    )

    def run(self) -> CheckResult:
        exe = shutil.which("lms")
        listening = _is_port_listening(1234)

        if not exe:
            if listening:
                return CheckResult(
                    check_id=self.id,
                    name=self.name,
                    category=self.category,
                    status=Status.OK,
                    summary="Local server listening on :1234 (lms CLI not on PATH)",
                    details=["Port 1234: listening", "CLI: lms not found on PATH"],
                    fix_hint="Run 'lms bootstrap' from LM Studio to add the lms CLI to PATH.",
                )
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="lms not found on PATH and port 1234 is not listening",
                fix_hint="Install LM Studio from https://lmstudio.ai if you run local LLMs.",
            )

        version = ""
        try:
            proc = subprocess.run(
                [exe, "--version"],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            lines = (proc.stdout or proc.stderr or "").strip().splitlines()
            version = lines[0] if lines else "lms installed"
        except (OSError, subprocess.SubprocessError):
            version = "unknown version"

        port_note = "server listening on :1234" if listening else "server not listening on :1234"
        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"{version} ({port_note})",
            details=[f"Executable: {exe}", f"Port 1234: {'listening' if listening else 'closed'}"],
        )
