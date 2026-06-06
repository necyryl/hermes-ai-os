"""
Simple single-pass router (alternative to orchestrator.py).

bot.py uses orchestrate() which has the full verification + escalation loop.
This router is the lightweight path: classify -> one agent -> reply.
Kept in sync with the post-Gemma design (DeepSeek workhorse, Claude CEO).
"""

from src.agents.deepseek import classify_intent, call_deepseek
from src.agents.qwen import call_qwen
from src.agents.codex_coder import call_codex_coder
from src.agents.claude_ceo import call_claude_ceo
from src import memory_manager as mem

DEEPSEEK_INTENTS = {"simple_chat", "copywriting", "status_check"}
CODEX_INTENTS = {"frontend", "fullstack"}
QWEN_INTENTS = {"backend", "automation"}
CEO_INTENTS = {"architecture", "business", "analysis", "critical"}


def _agent_for(intent: str) -> str:
    if intent in DEEPSEEK_INTENTS:
        return "DeepSeek"
    if intent in CODEX_INTENTS:
        return "Codex"
    if intent in QWEN_INTENTS:
        return "Qwen"
    return "Claude CEO"


def _tier_for(intent: str) -> str:
    return "opus" if intent in {"critical", "business", "architecture"} else "sonnet"


async def route(user_message: str, user_id: int = 0) -> tuple[str, str]:
    """Classify intent → select agent → return (agent_label, response)."""
    intent = await classify_intent(user_message)
    agent = _agent_for(intent)

    mem.add_message(user_id, "user", user_message)
    mem.set_active_task(user_id, intent=intent, agent=agent)
    mem.update_working_context({"last_intent": intent})

    context = mem.build_context_for_agent(user_id, agent)

    if intent in DEEPSEEK_INTENTS:
        response = await call_deepseek(
            "Ти Hermes-асистент. Відповідай коротко українською.",
            user_message,
        )
    elif intent in CODEX_INTENTS:
        response = await call_codex_coder(user_message, context=context)
    elif intent in QWEN_INTENTS:
        response = await call_qwen(user_message, context=context)
    else:
        response = await call_claude_ceo(user_message, context=context, tier=_tier_for(intent))

    mem.add_message(user_id, "assistant", response, agent=agent)
    mem.clear_active_task(user_id)
    mem.update_working_context({"last_agent": agent})
    await mem.maybe_compress_session(user_id)

    return agent, response
