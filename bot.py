import logging
import os
from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

# === НАСТРОЙКИ ИЗ ПЕРЕМЕННЫХ ОКРУЖЕНИЯ ===
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# Автоответы
AUTO_RESPONSES = {
    "привет": "Здравствуйте! Чем могу помочь?",
    "цена": "Цены начинаются от 1000 руб. Подробнее — на сайте.",
    "спасибо": "Всегда пожалуйста! 😊",
    "поддержка": "Ваш запрос передан администратору. Ожидайте ответа.",
}

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text.lower()

    # Автоответ
    for key in AUTO_RESPONSES:
        if key in text:
            await update.message.reply_text(AUTO_RESPONSES[key])
            return

    # Пересылка админу
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"📩 Новое сообщение от @{user.username or '—'} (ID: {user.id}):\n\n{text}"
    )
    await update.message.reply_text("Спасибо за обращение! Администратор скоро ответит.")

async def handle_admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Админ отвечает — бот пересылает пользователю"""
    reply_msg = update.message.reply_to_message
    if not reply_msg:
        await update.message.reply_text("Ответьте на сообщение пользователя.")
        return

    # Извлекаем ID пользователя из текста
    try:
        original_text = reply_msg.text
        user_id = int(original_text.split("ID: ")[1].split(")")[0])
        await context.bot.send_message(chat_id=user_id, text=update.message.text)
        await update.message.reply_text("✅ Ответ отправлен.")
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: не удалось найти ID. {e}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Обработка сообщений от пользователей (все, кроме админа)
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & ~filters.User(ADMIN_ID),
        handle_user_message
    ))
    # Обработка ответов от админа
    app.add_handler(MessageHandler(
        filters.TEXT & filters.User(ADMIN_ID),
        handle_admin_reply
    ))

    app.run_polling()

if __name__ == "__main__":
    main()