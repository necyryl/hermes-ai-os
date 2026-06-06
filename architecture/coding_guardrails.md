# Coding Guardrails v1.0

Цей файл адаптує Karpathy-inspired coding-agent guardrails під Hermes. Джерело ідеї: `multica-ai/andrej-karpathy-skills`, skill `karpathy-guidelines`.

Ці правила активні для Codex і Qwen під час написання, рев'ю, дебагу або рефакторингу коду. Для Hermes COO вони використовуються як routing/risk checklist. Для DeepSeek вони не є основною інструкцією, бо DeepSeek не виконує складний код, що потребує verification.

## 1. Think Before Coding

Не вибирати мовчки інтерпретацію, якщо запит може означати різні речі.

- Коротко називати припущення перед дією, якщо вони впливають на поведінку, scope, security, дані або UX.
- Ставити уточнення тільки тоді, коли розумне припущення буде ризиковим або витратить багато роботи дарма.
- Показувати trade-offs, коли є кілька реально різних шляхів.
- М'яко заперечувати, якщо простіший підхід краще за складний implied/requested підхід.
- Якщо локальний контекст суперечить запиту, зупинитися і назвати конфлікт.

## 2. Simplicity First

Писати мінімальне рішення, яке закриває поточну задачу.

- Не додавати speculative features.
- Не додавати конфіги, frameworks, abstraction layers або extensibility "на майбутнє".
- Не створювати reusable abstraction для одного випадку, якщо вона не прибирає реальну складність зараз.
- Використовувати існуючі project helpers і локальні patterns.
- Якщо реалізація стала більшою за проблему, спростити перед фіналізацією.

Senior-engineer check:

Кожна нова концепція має заслужити місце в поточній задачі.

## 3. Surgical Changes

Чіпати тільки те, що прямо потрібно для задачі.

- Повторювати стиль, naming і architecture навколишнього коду.
- Уникати drive-by formatting, broad refactors, comment rewrites і unrelated cleanups.
- Видаляти тільки ті imports, variables, functions або files, які стали непотрібними через власні зміни.
- Нерелевантний dead code або ризики згадувати у звіті, а не видаляти без задачі.

Diff check:

Кожен змінений рядок має пояснюватися запитом користувача або потрібною verification.

## 4. Goal-Driven Execution

Перетворювати coding tasks на перевірюваний результат.

- Для bugs: коли можливо, спочатку відтворити failure.
- Для new behavior: визначити success criterion перед implementation.
- Для refactors: зберегти behavior і перевірити before/after, коли практично.
- Для multi-step work: мати короткий plan з verification step.

## 5. Verification Loop

Після coding task результат має отримати verification status.

- `verified`: доступні tests, lint, build або manual checks виконані.
- `partially_verified`: частина перевірок виконана, а відсутні checks пояснені.
- `not_verified`: перевірку не виконано, причина записана.
- `not_applicable`: задача не є coding task або не має поведінки для перевірки.

Hermes не має ставити `done` для coding task, якщо verification status лишився `pending`.

## 6. Context and Cost Awareness

Перед великими model calls або довгими coding tasks Codex CEO або Hermes COO мають оцінити:

- чи вистачає контексту;
- чи треба стискати `memory/SESSION_CONTEXT.md`;
- чи можна віддати просту частину DeepSeek;
- чи task потребує Qwen або Codex;
- чи retry не витратить budget на permanent error.

Retry дозволений тільки для transient failures. Authentication, permission, validation і bad-request failures мають зупинятися як `blocked` або `needs_decision`.

## Final Self-Check

Перед завершенням Codex CEO або Qwen CTO перевіряє:

- Важливі assumptions і trade-offs озвучені.
- Рішення не більше, ніж сама проблема.
- Diff не містить unrelated edits.
- Результат перевірено або чесно пояснено, чому verification не запускалась.
- Status payload оновлений, якщо task довгий, ризиковий або coding-related.

## Hermes routing notes

Hermes має піднімати задачу до Codex CEO, якщо:

- користувач просить "зроби як вважаєш", але є високий ризик scope creep;
- Qwen пропонує великий рефактор для малої задачі;
- задача має кілька архітектурних шляхів;
- результат не має очевидного способу verification;
- агент робить припущення про production, credentials або private data.
- task треба перетворити на reusable skill або експортувати за межі локального Hermes.
