from src.config import MEMORY_DIR


def load_memory() -> str:
    files = ["CLIENT_PROFILE.md", "SESSION_CONTEXT.md", "PROJECTS.md", "DECISIONS.md"]
    parts = []
    for f in files:
        path = MEMORY_DIR / f
        if path.exists():
            parts.append(f"=== {f} ===\n{path.read_text(encoding='utf-8')}")
    return "\n\n".join(parts)


def load_prompt(name: str) -> str:
    from src.config import PROMPTS_DIR
    path = PROMPTS_DIR / f"{name}.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""
