# Hermes x ECC Integration v1.0

## Призначення

Hermes є operator shell: він приймає задачі з Telegram, тримає контекст, маршрутизує моделі, веде статуси і повертає користувачу готовий результат.

ECC є reusable workflow layer: він дає ідеї для skills, rules, hooks, MCP-конфігів, session/status contracts, verification loops і cross-harness portability.

Цей документ фіксує, що саме варто інтегрувати з ECC у Hermes, а що не треба переносити.

## Що інтегрувати

### 1. Skills-first workflow

Повторювані workflow не мають залишатися тільки в prompt history або пам'яті Hermes.

Якщо задача повторилася кілька разів і має стабільний процес, її треба оформити як reusable skill:

- `skills/<skill-name>/SKILL.md` або майбутній Hermes-native аналог;
- чіткий `When To Use`;
- короткий процес;
- очікуваний output contract;
- правила безпеки і приватності.

Приклади кандидатів:

- landing-review;
- telegram-automation-setup;
- lead-form-backend;
- copywriting-ukrainian-brand-voice;
- project-status-handoff;
- workspace-surface-audit.

### 2. Cross-harness boundary

Durable behavior має жити у спільних інструкціях, skills і rules. Harness-specific частини мають бути тонкими адаптерами.

Для Hermes це означає:

- prompt/routing/memory rules живуть у цьому operating system;
- Telegram bot тільки завантажує ці правила і виконує runtime routing;
- модельні API, MCP і зовнішні сервіси підключаються через adapters;
- якщо workflow треба використовувати в Codex, Claude, Qwen CLI або іншому harness, його треба описати як skill, а не як Telegram-only команду.

### 3. Status and session contract

Hermes має повертати не тільки текстову відповідь, а й machine-readable status для довгих або ризикових задач.

Мінімальні поля:

- `task_id`;
- `status`;
- `intent`;
- `primary_agent`;
- `review_agent`;
- `risk_level`;
- `verification`;
- `cost_estimate`;
- `context_pressure`;
- `next_action`;
- `updated_at`.

Детальніше: `architecture/operator_status_contract.md`.

### 4. Verification loop

Кожен coding task має завершуватися одним із варіантів:

- `verified`: запущено доступні tests/lint/build/manual checks;
- `partially_verified`: перевірено тільки частину, причина названа;
- `not_verified`: перевірка недоступна або потребує рішення користувача.

Hermes не має позначати coding task як `done`, якщо verification status невідомий.

### 5. Context and cost gates

Перед великими задачами Hermes оцінює:

- чи вистачає контексту для безпечного виконання;
- чи потрібне стискання `memory/SESSION_CONTEXT.md`;
- чи варто маршрутизувати просту частину на дешевшу/легшу модель;
- чи є ризик нескінченного retry loop;
- чи потрібно зупинитися через budget або cost risk.

### 6. Sanitized import/export

Якщо локальний workflow Hermes планується публікувати або переносити в reusable ECC-style skill, спочатку треба прибрати:

- absolute local paths;
- API keys, cookies, OAuth файли і tokens;
- приватні email, телефони, контакти;
- raw workspace memory;
- client/account names, якщо вони не публічні;
- finance, health, CRM або private dataset details.

## Що не переносити

Не треба копіювати весь ECC-main у Hermes.

Не переносити:

- усі 250+ skills без потреби;
- чужі install manifests;
- raw hooks, які не підтримуються Telegram runtime;
- private Hermes exports;
- локальні шляхи і machine-specific state;
- command shims, якщо вони не мають прямої користі для Hermes.

## Роль ECC у Hermes MVP

Для MVP ECC використовується як архітектурний орієнтир, не як runtime dependency.

Перші практичні інтеграції:

1. `operator_status_contract.md` для статусів.
2. Skills-first lifecycle для повторюваних workflow.
3. Verification loop для coding tasks.
4. Context/cost gates у `model_matrix.md`.
5. Sanitization rules перед експортом workflow.

## Рішення

Hermes не стає клоном ECC. Hermes бере з ECC операційну зрілість: skills-first, status visibility, verification, portability і privacy-safe workflow reuse.
