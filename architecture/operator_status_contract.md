# Operator Status Contract v1.0

## Призначення

Цей контракт описує мінімальний machine-readable status, який Hermes має зберігати і повертати для задач. Він натхненний ECC HUD/status contract, але адаптований під Telegram operator shell.

Status потрібен, щоб:

- не губити довгі задачі;
- бачити, хто виконує роботу;
- відрізняти `done` від `partially_verified`;
- не приховувати risk/cost/context pressure;
- давати користувачу короткі, але чесні оновлення.

## Базовий payload

```json
{
  "schema_version": "hermes.operator-status.v1",
  "task_id": "task_2026_06_05_001",
  "status": "in_progress",
  "intent": "fullstack",
  "priority": "important",
  "primary_agent": "Qwen3-Coder-30B-A3B-Instruct",
  "review_agent": "Codex CEO",
  "risk_level": "medium",
  "verification": {
    "status": "pending",
    "checks": [],
    "notes": ""
  },
  "cost": {
    "budget_state": "unknown",
    "model_route": "qwen_local",
    "retry_count": 0
  },
  "context": {
    "pressure": "normal",
    "memory_files_used": [
      "memory/CLIENT_PROFILE.md",
      "memory/SESSION_CONTEXT.md"
    ]
  },
  "next_action": "implement",
  "updated_at": "2026-06-05T00:00:00Z"
}
```

## Дозволені статуси

| Status | Значення |
|---|---|
| `queued` | Задача прийнята, але ще не виконується. |
| `in_progress` | Задача виконується. |
| `needs_decision` | Потрібне рішення користувача. |
| `blocked` | Немає доступу, контексту, інструментів або є повторюваний blocker. |
| `partially_verified` | Результат є, але перевірка неповна. |
| `done` | Результат готовий і verification status зрозумілий. |

## Verification status

| Verification | Коли використовувати |
|---|---|
| `pending` | Робота ще не дійшла до перевірки. |
| `verified` | Доступні checks виконані. |
| `partially_verified` | Частина checks виконана, частина недоступна. |
| `not_verified` | Перевірку не виконано, причина записана. |
| `not_applicable` | Для простого тексту або routing перевірка не потрібна. |

## Risk levels

| Risk | Приклади |
|---|---|
| `low` | Short reply, summary, чернетка copy. |
| `medium` | Local code change, non-production automation, docs. |
| `high` | Auth, payments, private data, deployment, public posting. |
| `critical` | Видалення даних, production mutation, spending money, legal/financial advice. |

## Context pressure

| Pressure | Дія |
|---|---|
| `normal` | Працювати як звичайно. |
| `elevated` | Стиснути контекст або обмежити scope. |
| `high` | Зробити checkpoint, summary або handoff перед наступним кроком. |
| `unsafe` | Зупинитися і попросити рішення або новий session context. |

## Telegram response mapping

Для користувача Hermes показує коротку версію:

```text
Статус: in_progress
Задача: fullstack
Виконавець: Qwen
Рев'ю: Codex CEO
Наступний крок: verification
```

Повний JSON зберігається у task store або майбутній database, а не спамиться в Telegram без потреби.

## Правило `done`

Hermes може ставити `done` тільки якщо:

- результат сформований;
- `verification.status` не є `pending`;
- ризикові дії не потребують user escalation;
- next_action або порожній, або явно необов'язковий.
