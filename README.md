# Hermes AI Operating System

> A personal multi-model AI team that lives in Telegram. One message in — verified code, text, or data out.

**Languages:** English · [Українська](README.uk.md)

Hermes routes every Telegram message to the cheapest capable model, runs the work,
**verifies code by actually running it**, escalates on failure, and replies with one
voice. It is built to do real engineering and content work on a single PC without
burning premium API limits.

---

## Why it exists

Most "AI agent" setups either route everything through one expensive model (and hit
limits) or trust a model's word that its code works (and ship broken output). Hermes
solves both:

- **Cost tiering** — ~90% of work runs on a free local model + a cheap cloud model.
  Premium models are reserved for planning, complex code, and critical review.
- **Real verification** — coding results are checked by running tests / lint / compile,
  not by asking a model "is this correct?". On failure, the error is fed back and the
  task is retried, then escalated to a stronger agent, then to the human.

## The team

| Agent | Role | Runs on |
|---|---|---|
| **Claude** | CEO — orchestration, strategy, analysis, quality gate, the single voice to the user | Claude Code CLI (Sonnet → Opus on critical) |
| **Codex** | Premium coder — complex frontend / fullstack | Codex CLI |
| **Qwen3-Coder** | Local coder — backend, scripts, simple tasks | Ollama (the only local model → no VRAM swap) |
| **DeepSeek** | Cloud workhorse — classification, text, copywriting, grunt, memory compaction | DeepSeek API (cheap, no hard rate wall) |
| **Hermes** | Operational layer — Telegram intake, routing, memory, verification, delivery | Python |

## Key features

- 🧠 **Two-level orchestration** — Claude decides *what*, Hermes decides *who*.
- 💸 **Token economy** — smallest capable model first; premium only when it earns its cost.
- ✅ **Machine verification loop** — run → fail → feed error back → retry → escalate.
- 🪜 **Escalation ladder** — `Qwen → Codex → Claude (Opus)` for code that keeps failing.
- 🗂️ **3-layer memory** — session → working → long-term, with cheap auto-compaction.
- 🛡️ **Guardrails in code** — human approval for money/critical actions; destructive
  commands are blocked before delivery.
- 🇺🇦 **Ukrainian-first** — talks to you in Ukrainian, keeps code/terms in English.

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env       # then fill in the values
ollama pull qwen3-coder:30b
python -m src.bot
```

Required in `.env`: `TELEGRAM_TOKEN`, `ALLOWED_USER_IDS`, `CLAUDE_EXE`, `CODEX_EXE`,
`DEEPSEEK_API_KEY`, `PROJECT_DIR`. See [docs/en/configuration.md](docs/en/configuration.md).

Prerequisites the repo does **not** bundle: Python 3.11+, [Ollama](https://ollama.com),
Claude Code CLI, Codex CLI.

## What it can do

Landing pages, backends & APIs, Telegram bots & automations, scrapers & data
pipelines, code review & refactoring, copywriting & translation, research summaries,
business analysis, and trading-*adjacent* tooling (data, backtests, alerts — never
order execution). Full catalogue: **[docs/en/capabilities.md](docs/en/capabilities.md)**.

## How a request flows

```
You (Telegram)
  → DeepSeek classifies intent
  → router picks a path:
      cheap  (chat / copy / status)        → DeepSeek, returned directly
      coder  (frontend / backend / ...)    → Qwen/Codex → machine-verify → retry/escalate
      CEO    (architecture / business / …) → Claude (Sonnet, Opus if critical)
  → Claude reviews important / verified results
  → reply delivered (guardrail-screened)
```

## Documentation

- [Architecture](docs/en/architecture.md) · [Архітектура](docs/uk/architecture.md)
- [Capabilities](docs/en/capabilities.md) · [Можливості](docs/uk/capabilities.md)
- [Configuration](docs/en/configuration.md) · [Налаштування](docs/uk/configuration.md)
- [Ukrainian Localisation Hermes Agents](ukrainian-localisation-hermes-agents/README.md)
- Deep design notes: [`architecture/`](architecture/)

## Project layout

```
src/            bot, orchestrator, router, memory, verification, guardrails
src/agents/     claude_ceo, codex_coder, qwen, deepseek
prompts/        system prompts per role
architecture/   design docs, model matrix, escalation & guardrail rules
memory/         3-layer memory (runtime data is gitignored)
docs/           bilingual documentation (en / uk)
```

## Security

`.env` and `memory/` runtime data are gitignored. **Never commit secrets or personal
memory.** If a bot token was ever exposed, revoke it in @BotFather.

## License

[MIT](LICENSE)
