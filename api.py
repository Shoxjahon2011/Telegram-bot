import asyncio
import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 External API bot is ready!\n"
        "/kurs — USD -> UZS rate\n"
        "/obhavo Samarkand — weather\n"
        "/tarjima en uz Hello world — translate",
        parse_mode="Markdown",
    )


async def kurs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10).json()
    uzs = r.get("rates", {}).get("UZS")
    await update.message.reply_text(f"💵 1 USD = *{uzs}* UZS", parse_mode="Markdown")


async def obhavo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = " ".join(context.args) or "Samarkand"
    url = f"https://wttr.in/{city}?format=%l:+%c+%t,+wind:+%w"
    res = requests.get(url, timeout=10)
    await update.message.reply_text(f"🌤 {res.text.strip()}")


async def tarjima(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 3:
        await update.message.reply_text("Example: `/tarjima en uz Good morning`", parse_mode="Markdown")
        return

    src, dst = context.args[0], context.args[1]
    text = " ".join(context.args[2:])
    r = requests.get(
        "https://api.mymemory.translated.net/get",
        params={"q": text, "langpair": f"{src}|{dst}"},
        timeout=10,
    ).json()
    translated = r.get("responseData", {}).get("translatedText", "Not found")
    await update.message.reply_text(f"🌍 Translation: *{translated}*", parse_mode="Markdown")


def main():
    if not TOKEN or TOKEN == "your_third_bot_token_here":
        print("ERROR: Set a valid BOT_TOKEN inside bot_api/.env")
        return

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("kurs", kurs))
    app.add_handler(CommandHandler("obhavo", obhavo))
    app.add_handler(CommandHandler("tarjima", tarjima))
    print("API bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
