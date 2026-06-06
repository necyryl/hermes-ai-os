"""
DeepSeek — cloud workhorse.

Replaces Gemma. Handles everything cheap and high-volume:
  - intent classification (first step of routing)
  - copywriting / text / short replies
  - memory compaction (summarizing old conversation)
  - grunt work: parsing, cleanup, boilerplate

Pay-per-token, no hard rate wall -> safe to throw lots of tasks at it.
OpenAI-compatible API. To route through a paid OpenCode/DeepSeek instance
instead, replace `call_deepseek` with a subprocess call to that CLI.
"""

import httpx
from src.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

_VALID_INTENTS = {
    "simple_chat", "copywriting", "frontend", "backend", "fullstack",
    "architecture", "automation", "business", "analysis", "critical", "status_check",
}

_CLASSIFY_SYSTEM = """Classify the user message into exactly one intent. Reply with ONLY the intent word, nothing else.

Intents:
- simple_chat: casual question, greeting, general conversation
- copywriting: texts, headlines, descriptions, CTA, marketing copy
- frontend: HTML, CSS, React, UI, landing page, design
- backend: API, database, auth, server, integrations
- fullstack: frontend + backend combined
- architecture: system design, agents, infrastructure, planning
- automation: Telegram bots, scripts, cron, webhooks, n8n
- business: strategy, product, monetization, decisions
- analysis: research, deep analysis, trade-offs, document review
- critical: production, money, publishing, sensitive data
- status_check: task status, progress, what's done

Reply with one word only."""


async def call_deepseek(
    system_prompt: str,
    user_message: str,
    timeout: int = 180,
    max_tokens: int = 4096,
) -> str:
    """Single-turn DeepSeek chat call. Returns assistant text or an error marker."""
    if not DEEPSEEK_API_KEY:
        return "❌ DeepSeek: DEEPSEEK_API_KEY не заданий у .env"

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
        "max_tokens": max_tokens,
    }
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{DEEPSEEK_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
    except httpx.TimeoutException:
        return "❌ DeepSeek: timeout перевищено."
    except httpx.HTTPStatusError as e:
        return f"❌ DeepSeek: HTTP {e.response.status_code}"
    except Exception as e:  # noqa: BLE001 - surface any transport error to orchestrator
        return f"❌ DeepSeek: error: {e}"


async def classify_intent(user_message: str) -> str:
    """Cheap intent classification. Falls back to simple_chat on any problem."""
    raw = await call_deepseek(_CLASSIFY_SYSTEM, user_message, timeout=60, max_tokens=8)
    if raw.startswith("❌"):
        return "simple_chat"
    word = raw.strip().lower().split()[0] if raw.strip() else "simple_chat"
    return word if word in _VALID_INTENTS else "simple_chat"


async def summarize(text: str, timeout: int = 90) -> str:
    """Compact a long conversation block into a short Ukrainian summary."""
    system = (
        "Стисни цей фрагмент розмови у короткий конспект українською. "
        "Зберігай рішення, факти, відкриті питання. Без води, до 6 рядків."
    )
    out = await call_deepseek(system, text, timeout=timeout, max_tokens=512)
    return text if out.startswith("❌") else out
