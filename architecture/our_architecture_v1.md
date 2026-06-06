# our_architecture_v1.md — Hermes AI Ecosystem Architecture

> ## ⚠️ Узгодження v1.1 (читай першим)
> Цей документ описував попередню модель ролей (Codex = CEO, Claude = CTO).
> **Реальний код v1.1 відрізняється** — нижче актуальна правда, за якою живе система:
> - **Claude = CEO** — оркестратор, стратегія, quality gate, єдиний голос до користувача. Тиринг: **Sonnet** за замовчуванням, **Opus** на critical/strategic/після провалу retry.
> - **Codex = coder** (premium) для складного frontend/fullstack.
> - **Qwen = єдиний локальний coder** (backend/scripts). Gemma **прибрана** (немає свопу VRAM).
> - **DeepSeek = cloud-workhorse**: класифікація, тексти, copywriting, чорнова, компакція памʼяті. Дешево, без rate-стіни → тримає обсяг.
> - **Verification = машинна** (запуск тестів/lint через `src/verification.py`), а не self-report.
> - **Ескалація коду:** Qwen → Codex → Claude(Opus); той самий агент ретраїть ≤2 рази з реальною помилкою.
> - **Guardrails** (`src/guardrails.py`): human-approval для critical/business, блокування деструктивних команд.
>
> Старі назви ролей нижче (Codex CEO / Claude CTO) лишені для історії; за поведінкою орієнтуйся на цей блок і `model_matrix.md` v3.

## Призначення

Hermes — це AI-екосистема з Telegram-ботом як головним інтерфейсом. Користувач пише задачі в Telegram, Hermes приймає повідомлення, визначає intent, підбирає правильну модель або агента, передає контекст, контролює статус і повертає готовий результат.

Головна мета системи — зменшити ручну рутину користувача і створити команду AI-ролей для розробки лендингів, backend, автоматизацій, copywriting і бізнес-рішень.

## Ролі

### User — Founder

Власник системи і фінальний decision maker.

Відповідає за:

- цілі;
- бізнес-пріоритети;
- фінальні рішення у ризикових ситуаціях;
- доступи, бюджети і зовнішні публікації.

### Codex CEO (GPT-4.5) — Orchestrator / Quality Gate

Головний оркестратор системи з великим контекстним вікном.

Відповідає за:

- фільтрацію: важливе / неважливе;
- розуміння цілі користувача;
- формування spec і декомпозицію задач;
- вибір виконавця та режиму Claude CTO;
- product decisions і архітектурні рішення;
- фінальний quality gate для бізнес-критичних результатів;
- ескалацію ризикових рішень до User.

### Claude CTO (Claude Code) — Executor · Verifier · Analyst

Єдиний агент системи з реальними інструментами: файлова система, термінал, читання і редагування файлів.

Три режими активації:

**Executor** — отримує spec від Codex CEO і виконує реальні зміни: читає файли, пише код, запускає команди, повертає verification status.

**Verifier** — отримує результат Qwen і незалежно перевіряє: відповідність spec, логіку, security, edge cases. Повертає `verified`, `partially_verified` або `not_verified`.

**Analyst** — отримує складне питання і досліджує реальний стан файлів і документів, формує аналіз з trade-offs і рекомендацією.

### Hermes COO — Telegram Orchestrator

Операційний диспетчер.

Відповідає за:

- прийом повідомлень у Telegram;
- intent classification;
- routing між моделями;
- task queue;
- статуси задач;
- пам'ять;
- передачу контексту;
- доставку результату користувачу.

### Qwen3-Coder-30B-A3B-Instruct — Fast Coder

Швидкий локальний coding agent для задач з чітким spec.

Відповідає за:

- frontend реалізацію (чіткий spec);
- backend реалізацію (чіткий spec);
- full-stack implementation;
- bug fixing;
- refactoring у межах задачі;
- scripts;
- landing pages;
- API integrations;
- швидкі draft-варіанти для Claude CTO Verifier.

### DeepSeek — Cloud Workhorse

Дешевий хмарний виконавець для обсягу (замінив Gemma).

Відповідає за:

- intent classification;
- короткі відповіді;
- summaries / компакцію памʼяті;
- copywriting drafts;
- перефразування;
- чорнову роботу: parsing, cleanup, boilerplate.

Pay-per-token, без жорсткого rate-ліміту → безпечно ставити багато задач.

## Рівні системи

### L1. User Interface

Telegram bot — основний канал взаємодії.

Користувач пише природною мовою:

- "зроби лендинг";
- "додай форму заявки";
- "перепиши hero";
- "створи backend endpoint";
- "поясни статус задачі".

### L2. Hermes Orchestration

Hermes приймає запит і виконує:

1. Читання повідомлення.
2. Intent classification.
3. Risk check.
4. Model routing.
5. Context packaging.
6. Task status update.
7. Result delivery.

### L3. Model Layer

Моделі і ролі (актуальні, v1.1):

- DeepSeek: класифікація, тексти, copywriting, чорнова, компакція (cloud workhorse).
- Qwen: єдиний локальний coder для задач з чітким spec (backend/scripts).
- Codex: premium coder — складний frontend/fullstack.
- Claude CEO: оркестратор, стратегія, quality gate, фінальне ревʼю (Sonnet→Opus).
- Hermes: операційна маршрутизація + machine-verification.

Routing описано в `architecture/model_matrix.md`.

### L4. Memory Layer

Пам'ять системи:

- `memory/CLIENT_PROFILE.md`: довгостроковий профіль користувача.
- `memory/SESSION_CONTEXT.md`: поточний контекст.
- `memory/PROJECTS.md`: активні проєкти.
- `memory/DECISIONS.md`: журнал рішень.

Hermes читає пам'ять перед маршрутизацією і оновлює її тільки тоді, коли інформація довгостроково корисна.

### L5. Quality Layer

Quality layer складається з:

- `AGENTS.md`: загальні правила.
- `architecture/coding_guardrails.md`: правила для coding tasks.
- `architecture/escalation_rules.md`: правила ризику.
- `architecture/ecc_integration.md`: ECC-inspired reusable workflow layer.
- `architecture/operator_status_contract.md`: machine-readable статус задач.
- `architecture/skills_lifecycle.md`: lifecycle для повторюваних workflow.
- Codex CEO review для важливих результатів.

Основні coding guardrails:

- Think Before Coding.
- Simplicity First.
- Surgical Changes.
- Goal-Driven Execution.
- Final Self-Check.

### L6. Task Layer

Task layer:

- `tasks/kanban.md` для простого стану задач;
- `architecture/operator_status_contract.md` як майбутній формат task payload;
- майбутня інтеграція з database, Notion, GitHub Issues або Kanban API;
- статуси: `queued`, `in_progress`, `needs_decision`, `blocked`, `partially_verified`, `done`.

`done` дозволений тільки тоді, коли verification status відомий: `verified`, `partially_verified`, `not_verified` з поясненням або `not_applicable`.

### L6.5. Skills Layer

Skills layer потрібен для повторюваних workflow.

Hermes має перетворювати стабільні задачі на reusable skills замість того, щоб щоразу покладатися на довгий prompt або ручну пам'ять.

Пріоритет routing:

1. Project-specific Hermes skill.
2. General Hermes skill.
3. ECC-style reusable skill.
4. Звичайний model routing за `architecture/model_matrix.md`.

Детально: `architecture/skills_lifecycle.md`.

### L7. Project Outputs

Система має створювати:

- лендинги;
- frontend components;
- backend endpoints;
- Telegram automations;
- scripts;
- copywriting;
- product docs;
- technical docs;
- reports.

## Основний flow

```text
User
  -> Telegram Bot
  -> Hermes COO (intent classification + risk check)
  -> Codex CEO (priority filter + executor selection)
  -> Gemma / Qwen / Claude CTO
  -> Hermes COO
  -> User
```

## Flow для coding task (clear spec)

```text
User asks for code
  -> Hermes classifies as frontend/backend/fullstack
  -> Codex CEO defines success criterion
  -> Qwen implements
  -> Claude CTO (Verifier): reviews result
  -> Hermes returns summary to User
```

## Flow для coding task (unclear spec або file edits)

```text
User asks for code change
  -> Hermes classifies
  -> Codex CEO forms spec
  -> Claude CTO (Executor): reads files, implements, runs checks
  -> Claude CTO returns verification status
  -> Hermes returns summary to User
```

## Flow для copywriting task

```text
User asks for copy
  -> Hermes classifies as copywriting
  -> Gemma drafts variants
  -> Codex CEO reviews if business-critical
  -> Hermes returns best options
```

## Flow для architecture / analysis task

```text
User asks architecture or analysis question
  -> Hermes routes to Claude CTO (Analyst)
  -> Claude CTO reads relevant files and documents
  -> Claude CTO returns analysis with trade-offs and recommendation
  -> Codex CEO reviews if strategic decision needed
  -> User receives recommendation
```

## Flow для strategic task

```text
User asks strategic/business/product question
  -> Hermes routes to Codex CEO
  -> Codex CEO analyzes trade-offs
  -> Escalates to User if money, publishing or production involved
```

## Decision ownership

| Decision type | Owner | Notes |
|---|---|---|
| Routine wording | Gemma | Low risk |
| Simple routing | Hermes | Based on model matrix |
| Code draft (clear spec) | Qwen | Within approved scope |
| File edits + verification | Claude CTO | Executor or Verifier mode |
| Deep analysis + trade-offs | Claude CTO | Analyst mode |
| Architecture | Codex CEO + Claude CTO (Analyst) | User if strategic |
| Product direction | Codex CEO | User approves major decisions |
| Money, production, publishing | User | Always escalate |

## Security and risk

Always escalate before:

- spending money;
- publishing externally;
- changing production;
- deleting important data;
- using credentials in a new place;
- exposing private data;
- making legal, financial or reputation-sensitive decisions.

Detailed rules: `architecture/escalation_rules.md`.

## Recommended repository structure

```text
hermes/
  AGENTS.md
  prompts/
    codex_ceo.md
    hermes_coo.md
    qwen_cto.md
    gemma_assistant.md
  architecture/
    our_architecture_v1.md
    model_matrix.md
    escalation_rules.md
    coding_guardrails.md
    ecc_integration.md
    operator_status_contract.md
    skills_lifecycle.md
  memory/
    CLIENT_PROFILE.md
    SESSION_CONTEXT.md
    PROJECTS.md
    DECISIONS.md
  tasks/
    kanban.md
  skills/
  src/
    bot/
    routing/
    memory/
    models/
    tasks/
```

## MVP implementation plan

1. Telegram intake
   Приймати повідомлення користувача.

2. Prompt loading
   Завантажувати `prompts/*.md`.

3. Memory loading
   Завантажувати `memory/*.md` у контекст.

4. Intent routing
   Визначати тип задачі і модель за `model_matrix.md`.

5. Skill lookup
   Якщо є відповідний reusable skill, застосувати його перед model call.

6. Model calls
   Викликати Gemma, Qwen або Codex CEO.

7. Task status
   Зберігати статуси за `operator_status_contract.md` у `tasks/kanban.md` або database.

8. Verification
   Для coding tasks записати verification status.

9. Response delivery
   Повертати користувачу короткий результат українською.

10. Review loop
   Для важливих задач проганяти результат через Codex CEO quality gate.

## Поточний статус

Status: architecture draft v1.

Готово:

- ролі агентів;
- prompt files;
- model matrix;
- escalation rules;
- coding guardrails;
- memory files;
- basic Kanban.
- ECC-inspired skills/status/verification architecture.

Наступне:

- реалізувати backend Telegram-бота;
- підключити локальний Qwen;
- підключити Gemma;
- зробити routing function;
- зробити skill lookup function;
- зробити memory update function;
- додати task persistence.
- додати status payload за `operator_status_contract.md`.
