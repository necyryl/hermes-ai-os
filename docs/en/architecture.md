# Architecture

## Overview

Hermes is a Telegram-fronted orchestrator that delegates each request to the cheapest
capable model, verifies code by running it, and replies with a single voice (Claude).

```
You (Telegram)
   │
   ▼
bot.py ──► orchestrator.py ──► agents (claude / codex / qwen / deepseek)
   ▲             │                     │
   │             ▼                     ▼
 reply      memory_manager        verification.py
            (3-layer memory)      (run tests/lint)
                                       │
                                  guardrails.py (screen + approval)
```

## Two-level orchestration

- **Strategic (Claude, the CEO).** Decides *what* to do: plan, decomposition, success
  criteria, final review. Expensive → used sparingly.
- **Tactical (Hermes / `orchestrator.py`).** Decides *who* runs each task, manages the
  verification loop, retries, escalation, formatting. Cheap → runs on every message.

## The team

| Agent | Module | Role | Tier |
|---|---|---|---|
| Claude | `agents/claude_ceo.py` | CEO, voice, quality gate | Sonnet → Opus |
| Codex | `agents/codex_coder.py` | complex frontend/fullstack | premium |
| Qwen3-Coder | `agents/qwen.py` | local coder (backend/scripts) | free, local |
| DeepSeek | `agents/deepseek.py` | classification, text, grunt, compaction | cheap, cloud |

> Gemma was removed in v1.1: keeping a single local model (Qwen) avoids VRAM swapping on
> a 16 GB GPU. DeepSeek absorbed Gemma's classification/text role and is cheaper.

## Request routing (`orchestrator.py`)

1. **Classify** intent with DeepSeek (cheap, fast).
2. Pick a path:
   - **Cheap** (`simple_chat`, `copywriting`, `status_check`) → DeepSeek, returned
     directly. No premium tokens spent.
   - **Coder** (`frontend`, `fullstack` → Codex; `backend`, `automation` → Qwen) → run
     the coding loop, then Claude synthesizes the result.
   - **CEO** (`architecture`, `business`, `analysis`, `critical`) → Claude answers
     directly.

## The coding loop (`_run_coding_task`)

This is the core safety mechanism. **Verification is objective — it runs the artifact,
it does not trust the model's self-report.**

```
produce (agent)
   → verify (run tests / lint / compile)   [src/verification.py]
       ├─ pass / not_applicable → accept → Claude synthesis
       └─ fail → feed the real error back
                 → retry same agent (≤ MAX_AGENT_RETRIES)
                 → still failing? climb the ladder: Qwen → Codex → Claude(Opus)
                 → ladder exhausted? escalate to the human (blocked)
```

`verification.py` only runs a **whitelist** of non-destructive commands (`compileall`,
`pytest`, `htmlhint`, …) in argv form (no shell), so a model result can never be turned
into `rm -rf`. If a required tool is absent, the check is honestly reported as
`not_applicable` rather than a false pass.

## Claude tiers (Sonnet vs Opus)

`_claude_tier()` chooses the model:

- **Sonnet** — default; routine orchestration, synthesis, analysis.
- **Opus** — `critical` / `business` / `architecture`, or any task escalated after a
  failed retry (irreversible scope, large blast radius).

This keeps premium spend on the ~10% of work that justifies it.

## Memory (`memory_manager.py`)

Three layers, all under `memory/`:

| Layer | Holds | Lifetime |
|---|---|---|
| **L1 Session** | live conversation, active task | in-RAM + per-user JSON, compacted past a limit |
| **L2 Working** | active context, tasks, summaries | `memory/working/*.json` |
| **L3 Long-term** | user profile, archived decisions | `memory/longterm/*.json` + archive |

`build_context_for_agent()` assembles a **scoped** snapshot per agent — cheap/coder
agents get a minimal slice, Claude gets the full picture. When a session grows past the
limit, the oldest half is summarized by DeepSeek (cheap) and pushed to L2.

## Guardrails (`guardrails.py`)

Code-level enforcement of `architecture/escalation_rules.md`:

- **Human approval** required for `critical` / `business` intents (money, publishing,
  production) — results are prefixed with an approval gate, never auto-executed.
- **Output screening** — any reply containing a destructive command pattern
  (`rm -rf`, `DROP TABLE`, force-push, disk format, …) is blocked before delivery.

## Cost economy

- **~90%** of volume rides on Qwen (free, local) + DeepSeek (cents, no rate wall).
- **~10%** premium: Codex for complex code, Claude Opus for critical review/escalation.
- **Verification is free** (runs locally) — never pay a premium model to "check" code.

## Hardware notes

- One local model only (Qwen) → no VRAM swap on a 16 GB GPU.
- Local tasks run **serially**; parallelism is pushed to the cloud (DeepSeek/Codex).

## Further reading

`architecture/our_architecture_v1.md`, `architecture/model_matrix.md`,
`architecture/coding_guardrails.md`, `architecture/escalation_rules.md`.
