# Changelog

## v1.1

**Architecture**
- **Removed Gemma.** Only one local model (Qwen) now runs → no VRAM swapping on a 16 GB GPU.
- **Added DeepSeek** as the cloud workhorse: intent classification, text/copywriting,
  grunt work, and memory compaction. Cheap, no hard rate wall.
- **Claude is the CEO** with explicit **Sonnet → Opus** tiering (Opus only for
  critical/strategic/escalated tasks).

**Reliability**
- **Real verification** (`src/verification.py`): coding results are checked by running
  whitelisted commands (`pytest`, `compileall`, `htmlhint`) instead of trusting model
  self-report or response length.
- **Escalation ladder**: same agent retries ≤ `MAX_AGENT_RETRIES` with the real error,
  then `Qwen → Codex → Claude(Opus)`, then escalation to the human.

**Safety**
- **Guardrails in code** (`src/guardrails.py`): human-approval gate for `critical` /
  `business` intents; destructive command patterns blocked before delivery.

**Project**
- Added `requirements.txt`, `.env.example`, bilingual `docs/` (en/uk), `LICENSE`.
- Docs reconciled to reflect Claude = CEO (previous docs labelled Codex = CEO).

## v1.0

- Initial Telegram multi-model setup: single bot, Claude/Codex/Qwen/Gemma, 3-layer
  memory, model matrix, escalation rules, coding guardrails, basic Kanban.
