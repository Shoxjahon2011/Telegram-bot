import asyncio
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📎 Fayl va rasm boti tayyor!\n"
        "Mengа rasm, PDF/fayl yoki ovozli xabar yuboring — o‘zim qaytaraman."
    )


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_id = update.message.photo[-1].file_id
    await update.message.reply_photo(photo=photo_id, caption="🖼 Rasmingiz qabul qilindi!")


async def handle_doc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    await update.message.reply_document(
        document=doc.file_id,
        caption=f"📄 Fayl qabul qilindi: {doc.file_name}",
    )


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    voice_id = update.message.voice.file_id
    await update.message.reply_voice(voice=voice_id, caption="🎙 Ovozli xabar qabul qilindi!")


def main():
    if not TOKEN or TOKEN == "ikkinchi_bot_tokeningiz":
        print("XATO: bot_media/.env fayliga haqiqiy BOT_TOKEN yozilmagan!")
        return

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_doc))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    print("Media bot ishlayapti...")
    app.run_polling()


if __name__ == "__main__":
    main()
