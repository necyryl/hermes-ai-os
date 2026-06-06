"""
3-layer memory system for Hermes AI.

L1 Session  — live conversation messages + active task state.
             Lives in RAM (dict per user). Backed up to memory/session/<user_id>.json.
             Cleared after session ends or compressed when > SESSION_MAX_MESSAGES.

L2 Working  — active projects, tasks, recent context.
             Lives in memory/working/*.json.
             Updated after every significant interaction.

L3 Longterm — user profile, archived decisions, learned patterns.
             Lives in memory/longterm/*.json + archive/.
             Rarely changes, never auto-deleted.
"""

import json
import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import PROJECT_DIR

SESSION_DIR = PROJECT_DIR / "memory" / "session"
WORKING_DIR = PROJECT_DIR / "memory" / "working"
LONGTERM_DIR = PROJECT_DIR / "memory" / "longterm"
ARCHIVE_DIR = LONGTERM_DIR / "archive"

SESSION_MAX_MESSAGES = 20
WORKING_MAX_DECISIONS = 30


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# L1: Session layer (in-memory, per user_id)
# ---------------------------------------------------------------------------

_sessions: dict[int, dict] = {}


def _session(user_id: int) -> dict:
    if user_id not in _sessions:
        path = SESSION_DIR / f"{user_id}.json"
        loaded = _read_json(path)
        _sessions[user_id] = loaded if loaded else {
            "user_id": user_id,
            "started_at": _now(),
            "messages": [],
            "active_task": None,
        }
    return _sessions[user_id]


def add_message(user_id: int, role: str, content: str, agent: str | None = None) -> None:
    s = _session(user_id)
    entry: dict[str, Any] = {"role": role, "content": content, "ts": _now()}
    if agent:
        entry["agent"] = agent
    s["messages"].append(entry)
    _flush_session(user_id)


def set_active_task(user_id: int, intent: str, agent: str, status: str = "in_progress") -> None:
    s = _session(user_id)
    s["active_task"] = {"intent": intent, "agent": agent, "status": status, "ts": _now()}
    _flush_session(user_id)


def clear_active_task(user_id: int) -> None:
    s = _session(user_id)
    s["active_task"] = None
    _flush_session(user_id)


def get_session_messages(user_id: int, last_n: int = 10) -> list[dict]:
    return _session(user_id)["messages"][-last_n:]


def _flush_session(user_id: int) -> None:
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    path = SESSION_DIR / f"{user_id}.json"
    _write_json(path, _sessions[user_id])


async def maybe_compress_session(user_id: int) -> None:
    """When session grows past limit, summarize oldest half and push to L2.

    Summarization uses DeepSeek (cheap) for a real condensed summary; on any
    failure it falls back to naive truncation so memory never blocks the flow.
    """
    s = _session(user_id)
    msgs = s["messages"]
    if len(msgs) < SESSION_MAX_MESSAGES:
        return

    half = len(msgs) // 2
    old_messages = msgs[:half]
    s["messages"] = msgs[half:]

    raw = _flatten_messages(old_messages)
    try:
        from src.agents.deepseek import summarize
        summary = await summarize(raw)
    except Exception:  # noqa: BLE001 - memory must never crash the request
        summary = raw
    _append_working_summary(user_id, summary)
    _flush_session(user_id)


def _flatten_messages(messages: list[dict]) -> str:
    lines = []
    for m in messages:
        role = m.get("agent") or m["role"]
        lines.append(f"{role}: {m['content'][:200]}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# L2: Working layer
# ---------------------------------------------------------------------------

def get_working_context() -> dict:
    return _read_json(WORKING_DIR / "context.json")


def update_working_context(updates: dict) -> None:
    ctx = get_working_context()
    ctx.update(updates)
    ctx["updated_at"] = _now()
    _write_json(WORKING_DIR / "context.json", ctx)


def get_working_tasks() -> list[dict]:
    data = _read_json(WORKING_DIR / "tasks.json")
    return data.get("tasks", [])


def upsert_task(task_id: str, updates: dict) -> None:
    data = _read_json(WORKING_DIR / "tasks.json")
    tasks = data.get("tasks", [])
    for t in tasks:
        if t.get("id") == task_id:
            t.update(updates)
            t["updated_at"] = _now()
            break
    else:
        tasks.append({"id": task_id, "created_at": _now(), "updated_at": _now(), **updates})
    _write_json(WORKING_DIR / "tasks.json", {"tasks": tasks, "updated_at": _now()})


def _append_working_summary(user_id: int, summary: str) -> None:
    path = WORKING_DIR / "summaries.json"
    data = _read_json(path)
    entries = data.get("entries", [])
    entries.append({"user_id": user_id, "summary": summary, "ts": _now()})
    entries = entries[-50:]
    _write_json(path, {"entries": entries})


def get_recent_summaries(n: int = 3) -> list[str]:
    data = _read_json(WORKING_DIR / "summaries.json")
    entries = data.get("entries", [])
    return [e["summary"] for e in entries[-n:]]


# ---------------------------------------------------------------------------
# L3: Longterm layer
# ---------------------------------------------------------------------------

def get_profile() -> dict:
    return _read_json(LONGTERM_DIR / "profile.json")


def update_profile(updates: dict) -> None:
    profile = get_profile()
    _deep_update(profile, updates)
    profile["updated_at"] = _now()
    _write_json(LONGTERM_DIR / "profile.json", profile)


def add_decision(decision: str, reason: str) -> None:
    data = _read_json(LONGTERM_DIR / "decisions.json")
    decisions = data.get("decisions", [])

    decisions.append({
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "decision": decision,
        "reason": reason,
    })

    if len(decisions) > WORKING_MAX_DECISIONS:
        _archive_old_decisions(decisions[:-WORKING_MAX_DECISIONS])
        decisions = decisions[-WORKING_MAX_DECISIONS:]

    _write_json(LONGTERM_DIR / "decisions.json", {
        "decisions": decisions,
        "updated_at": _now(),
    })


def _archive_old_decisions(old: list[dict]) -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    _write_json(ARCHIVE_DIR / f"decisions_{stamp}.json", {"decisions": old})


def get_recent_decisions(n: int = 5) -> list[dict]:
    data = _read_json(LONGTERM_DIR / "decisions.json")
    return data.get("decisions", [])[-n:]


def add_pattern(pattern: str) -> None:
    profile = get_profile()
    patterns = profile.get("patterns", [])
    if pattern not in patterns:
        patterns.append(pattern)
        profile["patterns"] = patterns[-20:]
        profile["updated_at"] = _now()
        _write_json(LONGTERM_DIR / "profile.json", profile)


# ---------------------------------------------------------------------------
# Context builder — what agents receive
# ---------------------------------------------------------------------------

def build_context_for_agent(user_id: int, agent_name: str) -> str:
    """Assembles the relevant memory snapshot an agent should see."""
    parts = []

    # L3: profile
    profile = get_profile()
    if profile.get("role") or profile.get("preferences"):
        prefs = profile.get("preferences", {})
        style = prefs.get("response_style", "")
        stack = ", ".join(prefs.get("tech_stack", [])) or "не вказано"
        patterns = "; ".join(profile.get("patterns", []))
        parts.append(
            f"## Профіль користувача\n"
            f"Роль: {profile.get('role', 'Founder')}\n"
            f"Стиль: {style}\n"
            f"Стек: {stack}\n"
            + (f"Паттерни: {patterns}\n" if patterns else "")
        )

    # L3: recent decisions (only for strategic agents)
    if agent_name in ("Codex CEO", "Claude CTO (Analyst)"):
        decisions = get_recent_decisions(3)
        if decisions:
            lines = [f"- {d['date']}: {d['decision']}" for d in decisions]
            parts.append("## Останні рішення\n" + "\n".join(lines))

    # L2: active working context
    ctx = get_working_context()
    if ctx.get("current_focus"):
        parts.append(f"## Поточний фокус\n{ctx['current_focus']}")
    if ctx.get("active_projects"):
        projects = "\n".join(f"- {p}" for p in ctx["active_projects"])
        parts.append(f"## Активні проєкти\n{projects}")

    # L2: open tasks (only relevant agents)
    if agent_name in ("Codex CEO", "Hermes COO"):
        tasks = get_working_tasks()
        open_tasks = [t for t in tasks if t.get("status") not in ("done", "archived")]
        if open_tasks:
            lines = [f"- [{t.get('status','?')}] {t.get('title', t.get('id'))}" for t in open_tasks[-5:]]
            parts.append("## Відкриті задачі\n" + "\n".join(lines))

    # L2: recent summaries of past conversation
    summaries = get_recent_summaries(2)
    if summaries:
        parts.append("## Контекст попередніх розмов\n" + "\n---\n".join(summaries))

    # L1: recent session messages
    messages = get_session_messages(user_id, last_n=8)
    if messages:
        lines = []
        for m in messages:
            role = m.get("agent") or m["role"]
            lines.append(f"{role}: {m['content'][:300]}")
        parts.append("## Поточна розмова\n" + "\n".join(lines))

    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _deep_update(base: dict, updates: dict) -> None:
    for k, v in updates.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _deep_update(base[k], v)
        else:
            base[k] = v
