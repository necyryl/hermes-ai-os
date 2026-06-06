# Escalation Rules v1.0

## Always escalate to User before

- Deleting important data.
- Publishing content externally.
- Exporting a Hermes workflow that may include private workspace state.
- Sending messages to clients, partners or public channels.
- Spending money.
- Changing production systems.
- Exposing or transferring private data.
- Using credentials, tokens or secrets in a new place.
- Making legal, financial or reputation-sensitive decisions.
- Making irreversible infrastructure changes.
- Continuing a task when cost/budget risk is no longer bounded.

## Escalate to Codex CEO before

- Changing product strategy.
- Approving final landing page copy for a business-critical project.
- Merging or deploying code.
- Changing model routing.
- Adding a new agent role.
- Rewriting architecture.
- Delegating high-risk work to Qwen.
- Creating a reusable skill from a local/private workflow.
- Marking a high-risk coding task as `done` with incomplete verification.
- Expanding Hermes runtime with ECC-inspired hooks, MCPs or adapters.

## Hermes can decide without escalation

- Which model handles routine intent.
- Whether to summarize long context.
- Whether to mark a task as `queued`, `in_progress`, `blocked` or `done`.
- Whether to ask DeepSeek for a draft.
- Whether to ask Qwen for implementation on low-risk local code tasks.
- Whether to use an existing low-risk skill for a matching task.
- Whether to mark a task `partially_verified` when the missing checks are clearly explained.

## Qwen can decide without escalation

- Small implementation details inside an approved task.
- Naming local variables and helper functions.
- Minor CSS/layout implementation choices.
- Test or lint commands when safe.

## DeepSeek can decide without escalation

- Short wording variants.
- Intent labels.
- Summaries.
- Simple Ukrainian phrasing.
- Grunt work: parsing, cleanup, boilerplate on non-sensitive data.

## Sanitization escalation

Before any workflow is reused outside the local Hermes workspace, check:

- no secrets, tokens, cookies or OAuth files;
- no private local paths;
- no private contacts, client names or account names;
- no raw finance, health, CRM or personal dataset details;
- credential requirements are described by provider only.

If any item is uncertain, escalate to Codex CEO. If publication or third-party sharing is involved, escalate to User.
