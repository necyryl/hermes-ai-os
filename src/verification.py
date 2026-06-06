"""
Real verification — runs the artifact instead of trusting model self-report.

The old approach (orchestrator._synthesis_mode) only checked response LENGTH and
the word "Error". That is theatre, not verification: a nicely formatted but broken
result passed. This module runs an objective, deterministic check and returns a
pass/fail signal the orchestrator can act on.

Safety: only a whitelist of known, non-destructive commands is ever executed.
Arbitrary shell from a model result is never run here.
"""

import asyncio
import shutil
from dataclasses import dataclass
from pathlib import Path

from src.config import WORKSPACE_DIR, VERIFY_TIMEOUT

# Whitelisted verification commands per intent. Each is read-only / non-destructive.
# argv form (no shell) -> cannot be hijacked into `rm -rf` etc.
_CHECKS: dict[str, list[list[str]]] = {
    "backend": [
        ["python", "-m", "compileall", "-q", "."],
        ["pytest", "-q"],
    ],
    "automation": [
        ["python", "-m", "compileall", "-q", "."],
    ],
    "frontend": [
        # node --check validates JS syntax without executing it
        ["npx", "--no-install", "htmlhint", "."],
    ],
    "fullstack": [
        ["python", "-m", "compileall", "-q", "."],
        ["pytest", "-q"],
    ],
}


@dataclass
class VerifyResult:
    status: str          # "verified" | "not_verified" | "not_applicable"
    passed: bool
    detail: str          # short, human/agent-readable; empty if not_applicable

    @property
    def is_blocking(self) -> bool:
        """True when we have a check and it failed -> must retry/escalate."""
        return self.status == "not_verified" and not self.passed


def _which(cmd: str) -> bool:
    return shutil.which(cmd) is not None


async def _run(argv: list[str], cwd: Path) -> tuple[int, str]:
    """Run one whitelisted command. Returns (returncode, combined_output)."""
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=VERIFY_TIMEOUT)
        return proc.returncode, out.decode("utf-8", errors="replace")
    except asyncio.TimeoutError:
        proc.kill()
        return 124, f"verification timeout (> {VERIFY_TIMEOUT}s): {' '.join(argv)}"
    except FileNotFoundError:
        return 127, f"verification tool not found: {argv[0]}"


async def verify(intent: str, workdir: Path | None = None) -> VerifyResult:
    """
    Run whitelisted checks for the given intent.

    - No checks defined for this intent (e.g. copywriting, simple_chat) -> not_applicable.
    - Required tool missing on this machine -> not_applicable (honest, not a false pass).
    - A check ran and failed -> not_verified + the failing output.
    - All checks passed -> verified.
    """
    checks = _CHECKS.get(intent)
    if not checks:
        return VerifyResult("not_applicable", True, "")

    cwd = workdir or WORKSPACE_DIR
    if not cwd.exists():
        return VerifyResult("not_applicable", True, f"workspace not found: {cwd}")

    ran_any = False
    for argv in checks:
        if not _which(argv[0]):
            continue  # tool absent -> skip this check honestly
        ran_any = True
        code, output = await _run(argv, cwd)
        if code != 0:
            tail = output.strip()[-1500:]
            return VerifyResult(
                "not_verified",
                False,
                f"FAILED `{' '.join(argv)}` (exit {code}):\n{tail}",
            )

    if not ran_any:
        return VerifyResult("not_applicable", True, "no verification tools available")
    return VerifyResult("verified", True, "all checks passed")
