import asyncio
import json
from src.config import CLAUDE_EXE, PROJECT_DIR
from src.memory import load_prompt, load_memory

MODES = ("executor", "verifier", "analyst")


async def call_claude(user_message: str, mode: str = "analyst", context: str = "", timeout: int = 300) -> str:
    system_prompt = load_prompt("claude_cto")
    ctx_block = f"\n\n## Контекст\n{context}" if context else ""
    full_prompt = f"{system_prompt}\n\n## Активний режим: {mode.upper()}{ctx_block}\n\n## Задача\n{user_message}"

    proc = await asyncio.create_subprocess_exec(
        CLAUDE_EXE,
        "--print",
        "--output-format", "text",
        "--no-session-persistence",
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
        return "❌ Claude CTO: timeout перевищено."

    output = stdout.decode("utf-8", errors="replace").strip()
    return output if output else "❌ Claude CTO: порожня відповідь."
