"""
Orchestration layer — token-economy + real verification.

Claude is CEO and the system's voice, but he is SPENT SPARINGLY:
  - cheap intents (chat, copy, status)  -> DeepSeek only, returned directly. No Claude.
  - coder intents (front/back/full/auto) -> Qwen/Codex do the work, machine-verified,
                                            Claude only synthesizes important results.
  - CEO intents (arch/business/analysis/critical) -> Claude directly.

Premium tiers (Codex, Claude Opus) are reserved for complex code, critical review,
and failed-retry escalation. The bulk runs on local Qwen (free) + DeepSeek (cents).

Verification is OBJECTIVE: we run the artifact (src/verification.py), we do not
trust a model's self-report. On failure we feed the error back and retry, then
escalate to a stronger agent, then to the human.
"""

import logging
from src.agents.deepseek import classify_intent, call_deepseek
from src.agents.qwen import call_qwen
from src.agents.codex_coder import call_codex_coder
from src.agents.claude_ceo import call_claude_ceo
from src import memory_manager as mem
from src import guardrails
from src.verification import verify
from src.config import MAX_AGENT_RETRIES

logger = logging.getLogger("hermes.orchestrator")

# --- Intent groups ---------------------------------------------------------
CHEAP_INTENTS = {"simple_chat", "copywriting", "status_check"}   # DeepSeek, no premium
QWEN_INTENTS  = {"backend", "automation"}                        # local coder
CODEX_INTENTS = {"frontend", "fullstack"}                        # premium coder
CEO_INTENTS   = {"architecture", "business", "analysis", "critical"}  # Claude direct
CODER_INTENTS = QWEN_INTENTS | CODEX_INTENTS

# Escalation ladder for coding work: weaker -> stronger.
_LADDER = ["qwen", "codex", "claude"]

# Memory scope per intent — never send heavy context to cheap/coder agents.
MEMORY_SCOPE = {
    "frontend": "minimal", "fullstack": "minimal",
    "backend": "minimal", "automation": "minimal",
    "simple_chat": "none", "copywriting": "none",
    "status_check": "working",
    "architecture": "full", "business": "full",
    "analysis": "full", "critical": "full",
}

LIGHT_SYNTHESIS_MAX_LEN = 3000
LIGHT_SYNTHESIS_MIN_LEN = 80
ERROR_MARKERS = ("❌", "timeout", "Error:", "error:", "Traceback", "не вдалося")

_COPY_SYSTEM = (
    "Ти Hermes-копірайтер. Пиши тексти українською, чисто й по суті. "
    "Без зайвих пояснень — одразу результат."
)


# --- Context ---------------------------------------------------------------
def _context_for(user_id: int, intent: str) -> str:
    scope = MEMORY_SCOPE.get(intent, "full")
    if scope == "none":
        return ""
    if scope == "minimal":
        messages = mem.get_session_messages(user_id, last_n=4)
        ctx = mem.get_working_context()
        parts = []
        if ctx.get("current_focus"):
            parts.append(f"Поточний фокус: {ctx['current_focus']}")
        if messages:
            lines = [f"{m.get('agent') or m['role']}: {m['content'][:200]}" for m in messages]
            parts.append("Остання розмова:\n" + "\n".join(lines))
        return "\n\n".join(parts)
    if scope == "working":
        tasks = mem.get_working_tasks()
        open_tasks = [t for t in tasks if t.get("status") not in ("done", "archived")]
        if not open_tasks:
            return ""
        lines = [f"- [{t.get('status')}] {t.get('title', t.get('id'))}" for t in open_tasks[-5:]]
        return "Відкриті задачі:\n" + "\n".join(lines)
    return mem.build_context_for_agent(user_id, "Claude CEO")


# --- Tier / mode helpers ---------------------------------------------------
def _claude_tier(intent: str, escalated: bool = False) -> str:
    """Opus only when it earns its cost: critical/strategic or after a failure."""
    if intent in {"critical", "business", "architecture"} or escalated:
        return "opus"
    return "sonnet"


def _synthesis_mode(subagent_result: str) -> str:
    if not subagent_result:
        return "full"
    if any(marker in subagent_result for marker in ERROR_MARKERS):
        return "full"
    if len(subagent_result) < LIGHT_SYNTHESIS_MIN_LEN:
        return "full"
    if len(subagent_result) > LIGHT_SYNTHESIS_MAX_LEN:
        return "full"
    return "light"


async def _call_coder(agent: str, message: str, context: str) -> str:
    if agent == "qwen":
        return await call_qwen(message, context=context)
    if agent == "codex":
        return await call_codex_coder(message, context=context)
    # 'claude' rung — Executor-style fallback for code that defeated the others.
    return await call_claude_ceo(message, context=context, tier="opus")


# --- Coding loop: produce -> verify -> retry -> escalate -------------------
async def _run_coding_task(intent: str, message: str, context: str) -> tuple[str, str, str]:
    """
    Returns (result_text, final_agent, verification_status).

    Ladder starts at the intent's natural owner and climbs on repeated failure.
    Within one agent we retry up to MAX_AGENT_RETRIES, feeding back the real error.
    """
    start = "codex" if intent in CODEX_INTENTS else "qwen"
    ladder = _LADDER[_LADDER.index(start):]

    last_result = ""
    last_status = "not_verified"

    for agent in ladder:
        attempt_msg = message
        for attempt in range(MAX_AGENT_RETRIES + 1):
            result = await _call_coder(agent, attempt_msg, context)
            last_result = result

            # Transport/agent error -> don't waste retries, climb the ladder.
            if any(m in result for m in ("❌", "timeout")):
                logger.warning("coder %s errored: %s", agent, result[:120])
                break

            vr = await verify(intent)
            last_status = vr.status

            if not vr.is_blocking:
                # verified or not_applicable -> accept this result
                return result, agent, vr.status

            # Verification failed -> feed the real error back and retry same agent.
            logger.info("verify failed (%s, attempt %d): %s", agent, attempt, vr.detail[:160])
            attempt_msg = (
                f"{message}\n\n## Попередня спроба не пройшла перевірку\n"
                f"{vr.detail}\n\nВиправ саме цю помилку. Не переписуй усе."
            )
        # exhausted retries for this agent -> next rung escalates automatically

    # Whole ladder exhausted -> hand back to human.
    return last_result, ladder[-1], last_status


# --- Main entry ------------------------------------------------------------
async def orchestrate(user_message: str, user_id: int = 0) -> str:
    intent = await classify_intent(user_message)
    mem.add_message(user_id, "user", user_message)
    mem.update_working_context({"last_intent": intent})

    context = _context_for(user_id, intent)

    # 1) CHEAP PATH — DeepSeek only, returned directly. No premium tokens spent.
    if intent in CHEAP_INTENTS:
        if intent == "copywriting":
            final = await call_deepseek(_COPY_SYSTEM, user_message)
        elif intent == "status_check":
            final = context or "Зараз відкритих задач немає."
        else:  # simple_chat
            final = await call_deepseek(
                "Ти Hermes — дружній асистент. Відповідай коротко українською.",
                user_message,
            )
        return await _finalize(user_id, final, "DeepSeek")

    # 2) CODER PATH — work + machine verification + escalation, then Claude review.
    if intent in CODER_INTENTS:
        result, agent, vstatus = await _run_coding_task(intent, user_message, context)

        if vstatus == "not_verified":
            # Nothing passed even after escalation -> tell the human plainly.
            final = (
                f"⚠️ Не вдалося довести задачу до робочого стану (агенти: до {agent}).\n"
                f"Остання перевірка не пройшла. Потрібне твоє рішення.\n\n"
                f"Останній результат:\n{result[:2500]}"
            )
            return await _finalize(user_id, final, agent, status="blocked")

        # Verified / not_applicable -> Claude does final synthesis.
        # Opus only if we had to escalate beyond the natural owner.
        escalated = agent == "claude" or (intent in QWEN_INTENTS and agent != "qwen")
        synthesis = _synthesis_mode(result)
        final = await call_claude_ceo(
            user_message=user_message,
            context=context,
            subagent_result=result,
            subagent_name=agent.capitalize(),
            synthesis_mode=synthesis,
            tier=_claude_tier(intent, escalated),
        )
        return await _finalize(user_id, final, "Claude CEO")

    # 3) CEO PATH — Claude answers directly (architecture/business/analysis/critical).
    final = await call_claude_ceo(
        user_message=user_message,
        context=context,
        tier=_claude_tier(intent),
    )

    # Human-approval gate: never present a critical/business action as auto-done.
    if guardrails.needs_human_approval(intent):
        final = "🔸 Потрібне твоє підтвердження перед виконанням:\n\n" + final

    return await _finalize(user_id, final, "Claude CEO")


async def _finalize(user_id: int, text: str, agent: str, status: str | None = None) -> str:
    # Block delivery of anything containing a destructive command.
    safe, reason = guardrails.screen_output(text)
    if not safe:
        text = f"⛔ Відповідь заблоковано guardrails: {reason}. Потрібен ручний перегляд."
        agent = "guardrails"

    mem.add_message(user_id, "assistant", text, agent=agent)
    mem.clear_active_task(user_id)
    mem.update_working_context({"last_agent": agent})
    await mem.maybe_compress_session(user_id)
    return text


def expected_duration(intent: str) -> int:
    if intent in CHEAP_INTENTS:
        return 10
    if intent in QWEN_INTENTS:
        return 60
    if intent in CODEX_INTENTS:
        return 50
    return 30
