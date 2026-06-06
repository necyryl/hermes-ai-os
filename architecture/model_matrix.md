# Model Matrix v3.0

> v3 changes: Gemma removed (only Qwen runs locally -> no VRAM swap).
> DeepSeek is the cloud workhorse. Claude is CEO with Sonnet/Opus tiering.
> Verification is machine-run, not model self-report.

## DeepSeek (cloud workhorse)

Use for:

- intent classification;
- short Ukrainian replies;
- summaries / memory compaction;
- copywriting drafts;
- message cleanup;
- grunt work: parsing, data cleanup, boilerplate;
- low-risk routine tasks;
- first-pass skill matching for simple tasks.

Cheap, pay-per-token, no hard rate wall -> the default for high task volume.

Do not use for:

- complex code requiring verification (use Qwen/Codex);
- architecture;
- production decisions;
- legal, financial or reputation-sensitive decisions.

## Qwen3-Coder-30B-A3B-Instruct

Use for:

- frontend implementation (clear spec);
- backend implementation (clear spec);
- full-stack feature implementation;
- bug fixing;
- refactoring within task scope;
- scripts;
- landing pages;
- API integrations;
- fast drafts for Claude Verifier to review.

Required guardrails:

- apply `architecture/coding_guardrails.md`;
- avoid speculative features;
- avoid drive-by refactors;
- return verification status: `verified`, `partially_verified` or `not_verified`.

Do not use for:

- final business strategy;
- final product approval;
- risky autonomous actions;
- decisions involving money, publishing or production without Codex CEO review;
- tasks requiring real file system access or shell commands (use Claude CTO).

## Claude CTO (Claude Code)

Three active modes. Codex CEO or Hermes specifies which mode to use.

**Executor mode** — use when:

- task requires real file changes or shell commands;
- spec from Codex CEO is clear and scoped;
- Qwen is not available or task needs real-time file context.

**Verifier mode** — use when:

- Qwen has returned a coding result;
- independent review is needed before marking task `done`;
- task touches security, production, or business-critical logic.

**Analyst mode** — use when:

- task requires deep analysis of existing files or documents;
- architecture decision with trade-offs is needed;
- complex reasoning about system design, cost, risk or product direction.

Required guardrails:

- always read files before editing (never assume file state);
- surgical changes only in Executor mode;
- return structured report: mode, task, result, verification, notes;
- do not mark `verified` if actual check was not performed.

Do not use for:

- simple classification or short copy (use Gemma);
- fast draft generation where verification is not needed (use Qwen);
- final strategic decisions (escalate to Codex CEO or User).

## Codex CEO (GPT-4.5)

Use for:

- orchestration: receiving user intent and deciding priority + executor;
- filtering important vs unimportant tasks;
- architecture planning;
- product decisions;
- task decomposition into specs;
- UX and conversion review;
- final quality gate for business-critical results;
- escalation decisions to User;
- creating or reviewing reusable skills;
- deciding cross-harness architecture boundaries.

Do not use for:

- repetitive low-value summaries (use Gemma);
- simple classification (use Gemma);
- direct file edits or shell commands (use Claude CTO);
- routine code drafts (use Qwen).

## Hermes COO

Use for:

- Telegram message intake;
- intent classification routing;
- task queue management;
- memory read/write;
- status tracking;
- model selection;
- skill lookup;
- context packaging for model calls;
- collecting and delivering outputs to user.

Do not use for:

- strategic decisions;
- complex coding;
- final quality approval.

## Default routing

| Intent | Primary | Verify / Review |
|---|---|---|
| simple_chat | DeepSeek | — (returned directly) |
| copywriting | DeepSeek | Claude CEO if business-critical |
| backend | Qwen | machine-verify → Claude CEO (Sonnet) |
| automation | Qwen | machine-verify → Claude CEO (Sonnet) |
| frontend | Codex | machine-verify → Claude CEO (Sonnet) |
| fullstack | Codex | machine-verify → Claude CEO (Sonnet) |
| architecture | Claude CEO (Opus) | User if strategic |
| business | Claude CEO (Opus) | Always escalate to User |
| analysis | Claude CEO (Sonnet) | Opus if strategic |
| critical | Claude CEO (Opus) → User | Always escalate |
| status_check | Hermes COO (memory) | — |

Coding escalation ladder on failed verification: Qwen → Codex → Claude (Opus).
Same agent retries ≤ MAX_AGENT_RETRIES with the real error before climbing.

## Claude tier (Sonnet vs Opus)

- Default **Sonnet** — routine orchestration, synthesis, analysis, well-scoped work.
- **Opus** — critical / business / architecture, and any task escalated after a
  failed retry. Auto-escalate to Opus when scope is irreversible or blast radius is large.

## Guardrail escalation

- Escalate from Qwen to Claude CTO (Verifier) when task touches security, production, or multi-file changes.
- Escalate from Claude CTO to Codex CEO when scope expands beyond spec or architecture changes are needed.
- Escalate from Codex CEO to User when money, publishing, production, or reputation risk is involved.

## Skill-first routing

Before choosing a model, Hermes checks whether a reusable skill exists.

Priority:

1. Project-specific Hermes skill.
2. General Hermes skill.
3. ECC-style reusable skill.
4. Model routing by this matrix.

## Cost and context routing

Prefer smallest capable model. Escalate only when complexity justifies it.

Use DeepSeek when: short, low-risk, text, classification, grunt — no file edits needed.
Use Qwen when: clear spec, local scope, backend/scripts, fast draft acceptable.
Use Codex when: complex frontend/fullstack code where quality matters.
Use Claude CEO when: planning, deep analysis, quality gate, or final review of critical work.

Bulk volume rides on Qwen (free) + DeepSeek (cents). Premium (Codex, Claude Opus)
is the 10% — complex code + critical review + escalation. Never route routine through premium.

## Retry rules

- Retry only transient model/API failures.
- Do not retry authentication, validation, permission or bad-request failures.
- Stop and mark `blocked` or `needs_decision` if retries increase cost without likely fix.
