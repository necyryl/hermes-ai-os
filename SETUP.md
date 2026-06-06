# SETUP — запуск на стаціонарному ПК

Цей файл — чек-ліст для сесії на новому ПК. Передай його Claude разом із проєктом:
«Налаштуй Hermes за SETUP.md».

## Що це за проєкт

AI-екосистема Hermes (Telegram-бот). Архітектура v1.1:
- **Claude** = CEO (Sonnet за замовчуванням, Opus на critical/strategic).
- **Qwen3-Coder** = єдиний локальний coder (Ollama).
- **Codex** = premium coder (складний код).
- **DeepSeek** = cloud-workhorse (класифікація, тексти, чорнова, компакція).
- Перевірка коду — машинна (`src/verification.py`), не self-report.
- Guardrails — `src/guardrails.py`.

Деталі: `architecture/our_architecture_v1.md`, `architecture/model_matrix.md`.

## Кроки налаштування

1. **Залежності**
   ```
   pip install -r requirements.txt
   ```

2. **Заповнити `.env`** (зараз там плейсхолдери). Потрібні значення:
   - `TELEGRAM_TOKEN` — від @BotFather (новий бот).
   - `ALLOWED_USER_IDS` — твій Telegram user_id (дізнатися: @userinfobot).
   - `CLAUDE_EXE` — повний шлях до claude.exe на цьому ПК.
   - `CODEX_EXE` — повний шлях до codex.exe.
   - `DEEPSEEK_API_KEY` — ключ з platform.deepseek.com.
   - `PROJECT_DIR` — абсолютний шлях до цієї папки.
   - `WORKSPACE_DIR` — (опц.) куди кодери пишуть артефакти; за замовчуванням `PROJECT_DIR/outputs`.

   > Claude у сесії може САМ знайти шляхи до `.exe` і прописати `PROJECT_DIR`.

3. **Локальні моделі (Ollama)**
   ```
   ollama pull qwen3-coder:30b
   ```
   Перевір, що Ollama слухає на `http://localhost:11434`.
   Примітка: на 16GB VRAM тримай гарячою ОДНУ модель (Qwen) — Gemma навмисно прибрана.

4. **Перевірка перед стартом**
   ```
   python -m compileall -q src
   ```

5. **Запуск**
   ```
   python -m src.bot
   ```
   або `run.bat`.

## Відомий вузол для дотягування

Верифікація запускає тести/lint у `WORKSPACE_DIR`. Щоб вона була реальною, кодери
мають писати артефакти на диск туди. Codex (агентний CLI) це вміє; для Qwen
(повертає текст) — або додати запис код-блоків у файли, або verify лишиться
`not_applicable`. Це єдине місце під конкретне середовище — обговорити з Claude.

## Безпека

- `.env` у `.gitignore` — не коміть і не пересилай його нікому.
- Якщо старий бот-токен колись світився — зроби `/revoke` у @BotFather.
