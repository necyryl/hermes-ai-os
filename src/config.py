import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

# --- Telegram ---
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
ALLOWED_USER_IDS = set(int(x) for x in os.environ["ALLOWED_USER_IDS"].split(","))

# --- Premium CLIs (used sparingly: plan + critical review + complex code) ---
CLAUDE_EXE = os.environ["CLAUDE_EXE"]
CODEX_EXE = os.environ["CODEX_EXE"]

# Claude model tiers. Default = Sonnet (cheap), escalate to Opus only for
# critical / strategic / failed-retry tasks. See router._claude_tier().
CLAUDE_SONNET_MODEL = os.getenv("CLAUDE_SONNET_MODEL", "claude-sonnet-4-6")
CLAUDE_OPUS_MODEL = os.getenv("CLAUDE_OPUS_MODEL", "claude-opus-4-8")

# --- Local model (ONLY one local model now — keeps VRAM hot, no swapping) ---
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen3-coder:30b")

# --- DeepSeek (cloud workhorse: classification, text, compaction, grunt) ---
# Cheap, pay-per-token, no hard rate wall -> safe for high task volume.
# OpenAI-compatible API. If you prefer routing through your paid OpenCode
# instance instead, swap the implementation in src/agents/deepseek.py.
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# --- Guardrails / limits ---
# Max retries of the SAME agent before escalating to a stronger one.
MAX_AGENT_RETRIES = int(os.getenv("MAX_AGENT_RETRIES", "2"))
# Verification command timeout (seconds).
VERIFY_TIMEOUT = int(os.getenv("VERIFY_TIMEOUT", "120"))

# --- Paths ---
PROJECT_DIR = Path(os.environ.get("PROJECT_DIR", Path(__file__).parent.parent))
PROMPTS_DIR = PROJECT_DIR / "prompts"
MEMORY_DIR = PROJECT_DIR / "memory"
# Where coders write artifacts that verification will run against.
WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", PROJECT_DIR / "outputs"))
