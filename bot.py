import os
import asyncio
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# ====== ВСТАВЬ СЮДА ======
TOKEN = "8277012897:AAGLHVT4ux9121B1ZHqoF3jNp1IuPbsxaoc"
ADMIN_ID_1 = 1660650690
ADMIN_ID_2 = 6652132739
GROUP_LINK = "https://t.me/+TykeuP4x4pg3NzYy"
# ==========================

users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📋 Перейти к регистрации", callback_data="register")]
    ]
    await update.message.reply_text(
        "Добро пожаловать!\nНажмите кнопку ниже для регистрации.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "register":
        users[query.from_user.id] = {"step": "name"}
        await query.message.reply_text("Введите ваше имя:")
        return

    if query.data == "send":
        user_id = query.from_user.id
        data = users.get(user_id)

        text = (
            f"📋 Новая анкета:\n\n"
            f"Имя: {data['name']}\n"
            f"Возраст: {data['age']}\n"
            f"Пол: {data['gender']}\n"
            f"ID: {user_id}"
        )

        keyboard = [
            [
                InlineKeyboardButton("✅ Принять", callback_data=f"accept_{user_id}"),
                InlineKeyboardButton("❌ Отказать", callback_data=f"reject_{user_id}"),
            ]
        ]

        await context.bot.send_message(ADMIN_ID_1, text, reply_markup=InlineKeyboardMarkup(keyboard))
        await context.bot.send_message(ADMIN_ID_2, text, reply_markup=InlineKeyboardMarkup(keyboard))

        await query.message.reply_text("Анкета отправлена на рассмотрение.")
        return

    if query.data.startswith("accept_"):
        user_id = int(query.data.split("_")[1])

        await context.bot.send_message(
            user_id,
            "🎉 Поздравляем!\n\n"
            "Ваша анкета была одобрена!\n"
            "Желаем приятно провести время с нами ❤️"
        )

        await context.bot.send_message(
            user_id,
            f"Вот ссылка для входа:\n{GROUP_LINK}"
        )

        await query.edit_message_reply_markup(None)
        return

    if query.data.startswith("reject_"):
        user_id = int(query.data.split("_")[1])

        await context.bot.send_message(
            user_id,
            "❌ К сожалению, ваша анкета не была одобрена."
        )

        await query.edit_message_reply_markup(None)
        return


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in users:
        return

    step = users[user_id].get("step")

    if step == "name":
        users[user_id]["name"] = update.message.text
        users[user_id]["step"] = "age"
        await update.message.reply_text("Введите ваш возраст:\n\n🔴 Главное: от 12+")
        return

    if step == "age":
        if not update.message.text.isdigit():
            await update.message.reply_text("Введите возраст числом.")
            return

        age = int(update.message.text)

        if age < 12:
            await update.message.reply_text(
                "❌ Доступ разрешён только с 12 лет.\nВам отказано."
            )
            users.pop(user_id)
            return

        users[user_id]["age"] = age
        users[user_id]["step"] = "gender"
        await update.message.reply_text("Введите ваш пол:")
        return

    if step == "gender":
        users[user_id]["gender"] = update.message.text
        users[user_id]["step"] = "done"

        keyboard = [
            [InlineKeyboardButton("📨 Отправить на одобрение", callback_data="send")]
        ]

        await update.message.reply_text(
            "Анкета заполнена.",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return


# =======================
# Новый асинхронный main с портом
# =======================
async def main():
    # Получаем порт из переменной окружения Render, если он есть, иначе 8443
    port = int(os.environ.get("PORT", 8443))
    
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    # Запуск бота (Render Web Service ждёт прослушивания порта)
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
