# Hermes Skills Lifecycle v1.0

## Призначення

Skills потрібні, щоб повторювані workflow не жили тільки у чаті, пам'яті або випадкових промптах. Це адаптація ECC skills-first під Hermes.

## Коли створювати skill

Створюй або пропонуй skill, якщо:

- один і той самий workflow повторився 2-3 рази;
- процес має стабільні кроки;
- є зрозумілий output contract;
- workflow можна виконувати без приватних деталей;
- skill зменшить майбутню ручну постановку задач.

Не створюй skill для одноразової задачі, сирої ідеї або workflow, який тримається на приватних credentials чи персональних даних.

## Мінімальна структура

```markdown
---
name: example-skill
description: Коли і навіщо використовувати skill.
origin: Hermes
---

# Example Skill

## When To Use

## Inputs

## Process

## Output Contract

## Safety Rules
```

## Lifecycle

1. Observe
   Hermes помічає повторюваний workflow.

2. Draft
   Gemma або Codex CEO формує короткий draft skill.

3. Sanitize
   Видаляються приватні дані, local paths, secrets і raw logs.

4. Review
   Codex CEO перевіряє, чи skill не занадто широкий і не дублює існуючий workflow.

5. Install
   Skill додається у Hermes skills directory або майбутній shared workflow pack.

6. Use
   Hermes routes matching tasks через skill.

7. Improve
   Після реального використання оновлюється тільки те, що доведено практикою.

## Sanitization checklist

Перед тим як skill стане reusable:

- замінити absolute paths на repo-relative або placeholders;
- прибрати tokens, API keys, cookies, OAuth files;
- прибрати приватні email, телефони, імена клієнтів і акаунтів;
- прибрати finance, health, CRM, private dataset details;
- прибрати raw logs з приватних інструментів;
- описати credential requirements тільки через назву provider.

## Routing

Hermes має пріоритизувати skills так:

1. Специфічний project skill.
2. Загальний Hermes skill.
3. ECC-style reusable skill.
4. Звичайний model routing за `architecture/model_matrix.md`.

## Quality gate

Skill вважається готовим, якщо:

- має чіткий trigger;
- не містить приватних даних;
- має output contract;
- не дублює вже існуючий skill без причини;
- його можна виконати в іншому session без прихованого контексту.
