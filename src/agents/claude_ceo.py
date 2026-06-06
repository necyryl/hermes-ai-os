import asyncio
from src.config import CLAUDE_EXE, PROJECT_DIR, CLAUDE_SONNET_MODEL, CLAUDE_OPUS_MODEL
from src.memory import load_prompt

# Light synthesis prompt — ~60 tokens vs ~289 for full system prompt
_LIGHT_PROMPT = """Ти Claude, AI-асистент. Інший агент виконав задачу користувача.
Перевір результат. Якщо він правильний — подай його природно своїми словами, без зайвих коментарів.
Якщо є проблема — виправ. Відповідай українською."""


def _model_for_tier(tier: str) -> str:
    """sonnet (default, cheap) | opus (critical / strategic / escalation)."""
    return CLAUDE_OPUS_MODEL if tier == "opus" else CLAUDE_SONNET_MODEL

_DIRECT_PROMPT_CACHE: str | None = None


def _get_system_prompt() -> str:
    global _DIRECT_PROMPT_CACHE
    if _DIRECT_PROMPT_CACHE is None:
        _DIRECT_PROMPT_CACHE = load_prompt("claude_ceo")
    return _DIRECT_PROMPT_CACHE


async def call_claude_ceo(
    user_message: str,
    context: str = "",
    subagent_result: str | None = None,
    subagent_name: str | None = None,
    synthesis_mode: str | None = None,   # 'light' | 'full' | None
    tier: str = "sonnet",                # 'sonnet' (default) | 'opus' (critical/strategic)
    timeout: int = 300,
) -> str:
    """
    synthesis_mode:
      None  — no subagent involved, Claude responds directly (full prompt + context)
      'light' — subagent returned clean result, minimal overhead (~60 token prompt)
      'full'  — subagent result needs real review (full prompt + context)

    tier: which Claude model to spend. Default Sonnet; Opus only for
    critical / strategic / failed-retry tasks (see orchestrator).
    """

    if synthesis_mode == "light":
        # LIGHT PATH: minimal tokens
        # Prompt: ~60 | Context: 0 | Subagent result: as-is | Task: ~20
        blocks = [
            _LIGHT_PROMPT,
            f"## Результат від {subagent_name}\n{subagent_result}",
            f"## Запит користувача\n{user_message}",
        ]
    else:
        # FULL PATH: system prompt + context + optional subagent result
        blocks = [_get_system_prompt()]

        if context:
            blocks.append(f"## Контекст\n{context}")

        if subagent_result and subagent_name:
            blocks.append(
                f"## Результат від {subagent_name}\n"
                f"{subagent_result}\n\n"
                f"Перевір, виправ якщо потрібно, подай користувачу як свою відповідь."
            )

        blocks.append(f"## Запит користувача\n{user_message}")

    full_prompt = "\n\n".join(blocks)

    proc = await asyncio.create_subprocess_exec(
        CLAUDE_EXE,
        "--print",
        "--output-format", "text",
        "--no-session-persistence",
        "--model", _model_for_tier(tier),
        # NOTE: --dangerously-skip-permissions lets Claude run tools without prompts,
        # which is required for non-interactive --print mode but is the main risk
        # surface. Destructive output is screened by src/guardrails.py before delivery.
        "--dangerously-skip-permissions",
        "-p", full_prompt,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(PROJECT_DIR),
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        return "Вибач, обробка зайняла надто довго. Спробуй ще раз або уточни задачу."

    output = stdout.decode("utf-8", errors="replace").strip()
    return output if output else "Не вдалося отримати відповідь. Спробуй ще раз."
