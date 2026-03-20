import sqlite3
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

import os
TOKEN = os.getenv("8674524098:AAFUX2vICl7BTVWJCt5zK64JL25xCcrZUq0")

# подключение к базе
conn = sqlite3.connect("tracks.db", check_same_thread=False)
cursor = conn.cursor()

# создаём таблицу
cursor.execute("""
CREATE TABLE IF NOT EXISTS tracks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    track TEXT
)
""")
conn.commit()

user_states = {}

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 Бот для предложки музыки\n\n"
        "/write — добавить трек\n"
        "/read — список треков"
    )

# /write
async def write(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_states[update.message.from_user.id] = True
    await update.message.reply_text("✍️ Напиши трек:")

# /read
async def read(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cursor.execute("SELECT track FROM tracks")
    rows = cursor.fetchall()

    if not rows:
        await update.message.reply_text("Пока пусто 😢")
        return

    text = "📃 Список треков:\n\n"
    for i, row in enumerate(rows, 1):
        text += f"{i}. {row[0]}\n"

    await update.message.reply_text(text)

# обработка сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    # если пользователь НЕ в режиме добавления
    if not user_states.get(user_id):
        await update.message.reply_text(
            "❗ Используй /write чтобы добавить трек"
        )
        return

    # если в режиме добавления
    track = update.message.text
    username = update.message.from_user.username or "unknown"

    cursor.execute(
        "INSERT INTO tracks (user, track) VALUES (?, ?)",
        (username, track)
    )
    conn.commit()

    user_states[user_id] = False
    await update.message.reply_text("✅ Трек добавлен!")

# запуск
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("write", write))
    app.add_handler(CommandHandler("read", read))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
