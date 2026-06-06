import asyncio
import json
from src.config import CODEX_EXE, PROJECT_DIR
from src.memory import load_prompt, load_memory


async def call_codex(user_message: str, context: str = "", timeout: int = 300) -> str:
    system_prompt = load_prompt("codex_ceo")
    ctx_block = f"\n\n## Контекст\n{context}" if context else ""
    full_prompt = f"{system_prompt}{ctx_block}\n\n## Задача від користувача\n{user_message}"

    proc = await asyncio.create_subprocess_exec(
        CODEX_EXE,
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "--json",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(PROJECT_DIR),
    )
    try:
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=full_prompt.encode("utf-8")),
            timeout=timeout,
        )
    except asyncio.TimeoutError:
        proc.kill()
        return "❌ Codex CEO: timeout перевищено."

    raw = stdout.decode("utf-8", errors="replace")
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
            if event.get("type") == "item.completed":
                text = event.get("item", {}).get("text", "")
                if text:
                    return text.strip()
        except json.JSONDecodeError:
            continue

    return "❌ Codex CEO: не вдалося отримати відповідь."
