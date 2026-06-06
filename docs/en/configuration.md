# Configuration

## Prerequisites

These are **not** bundled — install them on the host machine:

- **Python 3.11+**
- **[Ollama](https://ollama.com)** with the local coder model:
  ```bash
  ollama pull qwen3-coder:30b
  ```
- **Claude Code CLI** (provides `claude.exe`)
- **Codex CLI** (provides `codex.exe`)
- A **DeepSeek API key** — https://platform.deepseek.com

## Install

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Environment variables (`.env`)

| Variable | Required | Description |
|---|---|---|
| `TELEGRAM_TOKEN` | ✅ | Bot token from @BotFather |
| `ALLOWED_USER_IDS` | ✅ | Comma-separated Telegram user IDs allowed to use the bot |
| `CLAUDE_EXE` | ✅ | Full path to the Claude Code executable |
| `CODEX_EXE` | ✅ | Full path to the Codex executable |
| `DEEPSEEK_API_KEY` | ✅ | DeepSeek API key |
| `DEEPSEEK_BASE_URL` | — | Defaults to `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | — | Defaults to `deepseek-chat` |
| `CLAUDE_SONNET_MODEL` | — | Default Claude tier model name |
| `CLAUDE_OPUS_MODEL` | — | Escalation tier model name |
| `OLLAMA_BASE_URL` | — | Defaults to `http://localhost:11434` |
| `QWEN_MODEL` | — | Defaults to `qwen3-coder:30b` |
| `MAX_AGENT_RETRIES` | — | Retries per agent before escalating (default `2`) |
| `VERIFY_TIMEOUT` | — | Verification command timeout in seconds (default `120`) |
| `PROJECT_DIR` | ✅ | Absolute path to this project folder |
| `WORKSPACE_DIR` | — | Where coders write artifacts to verify (default `PROJECT_DIR/outputs`) |

Find your Telegram user ID with [@userinfobot](https://t.me/userinfobot).

## Run

```bash
python -m src.bot
# or on Windows:
run.bat
```

Verify the source compiles first:

```bash
python -m compileall -q src
```

## Bot commands

- `/start` — intro
- `/status` — system status
- `/memory` — memory snapshot (L1/L2/L3)
- `/remember decision | reason` — save a long-term decision

## The verification wiring point

`verification.py` runs whitelisted checks (`pytest`, `compileall`, `htmlhint`) in
`WORKSPACE_DIR`. For verification to be meaningful, coders must **write artifacts to
disk** there:

- **Codex** (agentic CLI) writes files directly — works out of the box.
- **Qwen** returns text — to verify it, extract code blocks to files, or leave the check
  as `not_applicable`.

This is the one integration point to adapt to your environment.

## Security checklist

- `.env` and `memory/` runtime data are gitignored — keep it that way.
- Never commit a real token; if one leaked, `/revoke` it in @BotFather.
- `--dangerously-skip-permissions` is used for non-interactive Claude calls; destructive
  output is screened by `guardrails.py`, but review the risk before exposing the bot
  beyond your own `ALLOWED_USER_IDS`.
