import httpx
from src.config import OLLAMA_BASE_URL, QWEN_MODEL
from src.memory import load_prompt, load_memory


async def call_qwen(user_message: str, context: str = "", timeout: int = 300) -> str:
    system_prompt = load_prompt("qwen_cto")
    if context:
        system_prompt += f"\n\n## Контекст\n{context}"

    payload = {
        "model": QWEN_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
