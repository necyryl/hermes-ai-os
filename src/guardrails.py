"""
Guardrails for autonomous operation.

Two concerns:
  1. Escalation: which intents must NOT be auto-resolved and instead require the
     human user to approve (money, publishing, production, secrets).
  2. Dangerous output: refuse to deliver a result that proposes destructive shell.

This is the code-level enforcement of architecture/escalation_rules.md, so the
rules are not just documentation.
"""

import re

# Intents that always require human approval before any irreversible step.
HUMAN_APPROVAL_INTENTS = {"critical", "business"}

# Patterns that should never be auto-executed or silently delivered.
_DANGEROUS_PATTERNS = [
    r"\brm\s+-rf\b",
    r"\bmkfs\b",
    r"\bdd\s+if=",
    r":\(\)\s*\{",                 # fork bomb
    r"\bgit\s+push\b.*\b--force\b",
    r"\bDROP\s+(TABLE|DATABASE)\b",
    r"\bformat\s+[A-Za-z]:",       # Windows disk format
    r"\bRemove-Item\b.*-Recurse.*-Force",
]
_DANGEROUS_RE = re.compile("|".join(_DANGEROUS_PATTERNS), re.IGNORECASE)


def needs_human_approval(intent: str) -> bool:
    return intent in HUMAN_APPROVAL_INTENTS


def contains_dangerous_command(text: str) -> bool:
    return bool(text and _DANGEROUS_RE.search(text))


def screen_output(text: str) -> tuple[bool, str]:
    """
    Returns (safe, reason). If unsafe, the orchestrator should block delivery
    and escalate to the user instead of acting on / sending the result.
    """
    if contains_dangerous_command(text):
        return False, "output contains a potentially destructive command"
    return True, ""
