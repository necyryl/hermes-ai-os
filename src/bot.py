import asyncio
import logging
from telegram import Update, Message
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters

from src.config import TELEGRAM_TOKEN, ALLOWED_USER_IDS
from src.orchestrator import orchestrate, expected_duration
from src.agents.deepseek import classify_intent
from src import memory_manager as mem

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("hermes")

STATUS_MESSAGES = {
    "simple_chat":   "Думаю...",
    "copywriting":   "Пишу текст...",
    "frontend":      "Передаю задачу Codex, чекай...",
    "fullstack":     "Передаю задачу Codex, це може зайняти хвилину...",
    "backend":       "Qwen пише код...",
    "automation":    "Qwen налаштовує автоматизацію...",
    "architecture":  "Аналізую архітектуру...",
    "business":      "Думаю над стратегією...",
    "analysis":      "Досліджую питання...",
    "critical":      "Оцінюю ризики...",
    "status_check":  "Перевіряю статус...",
}

STATUS_THRESHOLD_SECONDS = 6  # надсилати статус якщо задача довша за N секунд


def is_allowed(user_id: int) -> bool:
    return user_id in ALLOWED_USER_IDS


async def _keep_typing(bot, chat_id: int, stop_event: asyncio.Event):
    """Підтримує 'typing...' поки не отримає сигнал зупинки."""
    while not stop_event.is_set():
        await bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=4.0)
        except asyncio.TimeoutError:
            pass


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not is_allowed(user.id):
        await update.message.reply_text("⛔ Доступ заборонено.")
        return

    text = update.message.text or ""
    if not text.strip():
        return

    chat_id = update.effective_chat.id
    stop_typing = asyncio.Event()

    # Запускаємо typing у фоні
    typing_task = asyncio.create_task(
        _keep_typing(context.bot, chat_id, stop_typing)
    )

    # Таймер для статус-повідомлення
    status_msg: Message | None = None
    intent_for_status: str | None = None

    async def send_status_after_delay():
        nonlocal status_msg, intent_for_status
        # Швидка класифікація щоб знати який статус показати
        intent_for_status = await classify_intent(text)
        threshold = STATUS_THRESHOLD_SECONDS
        await asyncio.sleep(threshold)
        if not stop_typing.is_set():
            status_text = STATUS_MESSAGES.get(intent_for_status, "Обробляю...")
            status_msg = await update.message.reply_text(f"⏳ {status_text}")

    status_task = asyncio.create_task(send_status_after_delay())

    try:
        response = await orchestrate(text, user_id=user.id)
    except Exception as e:
        logger.exception("Orchestration error")
        response = f"Щось пішло не так: {e}"
    finally:
        stop_typing.set()
        status_task.cancel()
        typing_task.cancel()
        try:
            await typing_task
        except asyncio.CancelledError:
            pass

    # Видаляємо статус-повідомлення якщо воно з'явилось
    if status_msg:
        try:
            await status_msg.delete()
        except Exception:
            pass

    # Надсилаємо фінальну відповідь
    if len(response) <= 4096:
        await update.message.reply_text(response)
    else:
        for i in range(0, len(response), 4000):
            await update.message.reply_text(response[i:i + 4000])


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ Доступ заборонено.")
        return
    await update.message.reply_text(
        "👋 Hermes AI запущено.\n\n"
        "Я Claude — твій AI-асистент. Просто пиши задачу.\n\n"
        "Команди:\n"
        "/memory — стан пам'яті\n"
        "/remember рішення | причина — зберегти рішення\n"
        "/status — стан системи"
    )


async def handle_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    await update.message.reply_text(
        "✅ Система активна\n\n"
        "Виконавці: Qwen (локальний) · Codex (складний код) · DeepSeek (чорнова)\n"
        "Координатор: Claude CEO (Sonnet → Opus на critical)"
    )


async def handle_memory(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    user_id = update.effective_user.id
    profile = mem.get_profile()
    tasks = mem.get_working_tasks()
    decisions = mem.get_recent_decisions(3)
    messages = mem.get_session_messages(user_id, last_n=5)
    ctx = mem.get_working_context()
    open_tasks = [t for t in tasks if t.get("status") not in ("done", "archived")]

    text = "🧠 Стан пам'яті\n\n"
    text += f"L1 Session — {len(messages)} повідомлень"
    if ctx.get("last_intent"):
        text += f", останній intent: {ctx['last_intent']}"
    text += f"\n\nL2 Working — {len(open_tasks)} відкритих задач\n"
    for t in open_tasks[-3:]:
        text += f"  · [{t.get('status','?')}] {t.get('title', t.get('id','?'))}\n"
    text += f"\nL3 Longterm — {len(decisions)} рішень\n"
    for d in decisions[-2:]:
        text += f"  · {d['date']}: {d['decision'][:80]}…\n"

    await update.message.reply_text(text)


async def handle_remember(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        return
    args_text = " ".join(context.args) if context.args else ""
    if "|" in args_text:
        decision, reason = args_text.split("|", 1)
        mem.add_decision(decision.strip(), reason.strip())
        await update.message.reply_text("✅ Рішення збережено.")
    else:
        await update.message.reply_text("Формат: /remember рішення | причина")


def main() -> None:
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("status", handle_status))
    app.add_handler(CommandHandler("memory", handle_memory))
    app.add_handler(CommandHandler("remember", handle_remember))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Hermes bot started.")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
