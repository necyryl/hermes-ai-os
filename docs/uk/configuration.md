# Налаштування

## Передумови

Це **не** входить у репозиторій — встанови на машині-хості:

- **Python 3.11+**
- **[Ollama](https://ollama.com)** із локальною кодер-моделлю:
  ```bash
  ollama pull qwen3-coder:30b
  ```
- **Claude Code CLI** (дає `claude.exe`)
- **Codex CLI** (дає `codex.exe`)
- **DeepSeek API key** — https://platform.deepseek.com

## Встановлення

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Змінні середовища (`.env`)

| Змінна | Обовʼязкова | Опис |
|---|---|---|
| `TELEGRAM_TOKEN` | ✅ | Токен бота від @BotFather |
| `ALLOWED_USER_IDS` | ✅ | Telegram user_id через кому, кому дозволено бота |
| `CLAUDE_EXE` | ✅ | Повний шлях до виконуваного файлу Claude Code |
| `CODEX_EXE` | ✅ | Повний шлях до виконуваного файлу Codex |
| `DEEPSEEK_API_KEY` | ✅ | Ключ DeepSeek API |
| `DEEPSEEK_BASE_URL` | — | За замовчуванням `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | — | За замовчуванням `deepseek-chat` |
| `CLAUDE_SONNET_MODEL` | — | Назва моделі для тиру Sonnet |
| `CLAUDE_OPUS_MODEL` | — | Назва моделі для тиру ескалації |
| `OLLAMA_BASE_URL` | — | За замовчуванням `http://localhost:11434` |
| `QWEN_MODEL` | — | За замовчуванням `qwen3-coder:30b` |
| `MAX_AGENT_RETRIES` | — | Retry на агента перед ескалацією (типово `2`) |
| `VERIFY_TIMEOUT` | — | Таймаут команди верифікації, сек (типово `120`) |
| `PROJECT_DIR` | ✅ | Абсолютний шлях до цієї папки проєкту |
| `WORKSPACE_DIR` | — | Куди кодери пишуть артефакти для перевірки (типово `PROJECT_DIR/outputs`) |

Свій Telegram user_id дізнайся через [@userinfobot](https://t.me/userinfobot).

## Запуск

```bash
python -m src.bot
# або на Windows:
run.bat
```

Спершу перевір, що код компілюється:

```bash
python -m compileall -q src
```

## Команди бота

- `/start` — вступ
- `/status` — стан системи
- `/memory` — зріз памʼяті (L1/L2/L3)
- `/remember рішення | причина` — зберегти довгострокове рішення

## Вузол підключення верифікації

`verification.py` запускає whitelist-перевірки (`pytest`, `compileall`, `htmlhint`) у
`WORKSPACE_DIR`. Щоб верифікація мала сенс, кодери мають **писати артефакти на диск**
туди:

- **Codex** (агентний CLI) пише файли напряму — працює одразу.
- **Qwen** повертає текст — щоб перевірити, витягни код-блоки у файли або лиши перевірку
  як `not_applicable`.

Це єдине місце інтеграції під твоє середовище.

## Чек-ліст безпеки

- `.env` і робочі дані `memory/` — у gitignore, лиши так.
- Ніколи не коміть реальний токен; якщо світився — `/revoke` у @BotFather.
- `--dangerously-skip-permissions` використовується для неінтерактивних викликів Claude;
  деструктивний вивід екранує `guardrails.py`, але оціни ризик, перш ніж відкривати бота
  поза власними `ALLOWED_USER_IDS`.
