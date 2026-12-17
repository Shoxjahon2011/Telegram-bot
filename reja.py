import asyncio
import datetime
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⏰ Rejalashtirish boti tayyor!\n"
        "/eslat <soniya> <matn> — masalan: `/eslat 10 Kitob o‘qish`\n"
        "/kunlik — har kuni 08:00 da eslatmani yoqish",
        parse_mode="Markdown",
    )


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.send_message(chat_id=job.chat_id, text=f"🔔 Eslatma: {job.data}")


async def eslat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2 or not context.args[0].isdigit():
        await update.message.reply_text("Namuna: `/eslat 15 Dars boshlandi`", parse_mode="Markdown")
        return

    delay = int(context.args[0])
    text = " ".join(context.args[1:])
    context.job_queue.run_once(send_reminder, when=delay, chat_id=update.effective_chat.id, data=text)
    await update.message.reply_text(f"✅ {delay} soniyadan keyin eslataman.")


async def kunlik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    t = datetime.time(hour=8, minute=0)
    context.job_queue.run_daily(
        send_reminder,
        time=t,
        chat_id=chat_id,
        data="Xayrli tong! Bugungi rejalarni tekshiring.",
        name=f"daily_{chat_id}",
    )
    await update.message.reply_text("✅ Har kuni 08:00 da eslatma yoqildi.")


def main():
    if not TOKEN or TOKEN == "birinchi_bot_tokeningiz":
        print("XATO: bot_timer/.env fayliga haqiqiy BOT_TOKEN yozilmagan!")
        return

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("eslat", eslat))
    app.add_handler(CommandHandler("kunlik", kunlik))
    print("Timer bot ishlayapti...")
    app.run_polling()


if __name__ == "__main__":
    main()
