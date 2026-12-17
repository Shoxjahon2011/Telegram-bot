import asyncio
import os
from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from database import (
    init_db,
    add_or_update_user,
    add_points,
    get_user_points,
    get_schedule_by_day,
    add_lesson,
    add_homework,
    get_homework,
    add_announcement,
    get_latest_announcements,
)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["📅 Dushanba", "📅 Seshanba", "📅 Chorshanba"],
        ["📅 Payshanba", "📅 Juma", "📝 Vazifalarim"],
        ["⭐ Ballarim", "📢 E'lonlar"],
    ],
    resize_keyboard=True,
)


async def send_day_schedule(update: Update, day: str):
    lessons = get_schedule_by_day(day)
    if not lessons:
        await update.message.reply_text(
            f"'{day.capitalize()}' kuni uchun dars jadvali topilmadi.",
            reply_markup=MAIN_KEYBOARD,
        )
        return

    user = update.effective_user
    add_or_update_user(user.id, user.full_name)
    total_points = add_points(user.id, 5)

    lines = [f"📅 *{day.capitalize()} kuni dars jadvali:*\n"]
    for order, subject, time_range in lessons:
        lines.append(f"{order}. *{subject}* — `{time_range}`")
    lines.append(f"\n⭐ +5 ball qo‘shildi! Jami ball: *{total_points}*")

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_or_update_user(user.id, user.full_name)

    await update.message.reply_text(
        f"Salom, {user.first_name}! Maktab yordamchi botiga xush kelibsiz.\n\n"
        "Pastdagi tugmalardan foydalaning yoki buyruq yuboring:\n"
        "• `/jadval dushanba` — kunlik jadval\n"
        "• `/qosh_dars dushanba | 4 | Fizika | 11:15 - 12:00` — dars qo‘shish\n"
        "• `/vazifa_qosh Matematika | 10-mashq` — uy vazifasi qo‘shish (+10 ball)\n"
        "• `/vazifalar` — saqlangan uy vazifalari\n"
        "• `/elon_qosh Matn` — e’lon saqlash\n"
        "• `/elonlar` — so‘nggi e’lonlar",
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def jadval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Kunni yozing. Masalan: `/jadval dushanba`",
            parse_mode="Markdown",
            reply_markup=MAIN_KEYBOARD,
        )
        return
    await send_day_schedule(update, context.args[0])


async def qosh_dars(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = " ".join(context.args)
    parts = [p.strip() for p in raw.split("|")]
    if len(parts) != 4:
        await update.message.reply_text(
            "Format noto‘g‘ri.\nNamuna: `/qosh_dars dushanba | 4 | Fizika | 11:15 - 12:00`",
            parse_mode="Markdown",
        )
        return

    day, order_str, subject, time_range = parts
    if not order_str.isdigit():
        await update.message.reply_text("Dars tartib raqami son bo‘lishi kerak (masalan: 4).")
        return

    add_lesson(day, int(order_str), subject, time_range)
    await update.message.reply_text(
        f"✅ *{day.capitalize()}* jadvaliga *{subject}* qo‘shildi!",
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def vazifa_qosh(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = " ".join(context.args)
    parts = [p.strip() for p in raw.split("|", 1)]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        await update.message.reply_text(
            "Namuna: `/vazifa_qosh Matematika | 12-masalani ishlash`",
            parse_mode="Markdown",
        )
        return

    subject, task = parts
    user = update.effective_user
    add_or_update_user(user.id, user.full_name)
    add_homework(user.id, subject, task)
    total_points = add_points(user.id, 10)

    await update.message.reply_text(
        f"📝 Uy vazifasi saqlandi: *{subject}* — {task}\n"
        f"⭐ +10 ball berildi! Jami ball: *{total_points}*",
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def vazifalar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    items = get_homework(user.id)
    if not items:
        await update.message.reply_text(
            "Sizda hali saqlangan uy vazifalari yo‘q.\n"
            "Qo‘shish uchun: `/vazifa_qosh Fan | Vazifa matni`",
            parse_mode="Markdown",
            reply_markup=MAIN_KEYBOARD,
        )
        return

    lines = ["📝 *Sizning uy vazifalaringiz:*\n"]
    for idx, (_, subject, task) in enumerate(items[:10], start=1):
        lines.append(f"{idx}. *{subject}:* {task}")

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def ball(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_or_update_user(user.id, user.full_name)
    pts = get_user_points(user.id)
    await update.message.reply_text(
        f"⭐ {user.first_name}, sizning jami ballingiz: *{pts}*",
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def elon_qosh(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text(
            "Namuna: `/elon_qosh Ertangi yig‘ilish soat 08:15 da`",
            parse_mode="Markdown",
        )
        return

    add_announcement(text)
    await update.message.reply_text("📢 E’lon bazaga saqlandi!", reply_markup=MAIN_KEYBOARD)


async def elonlar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    items = get_latest_announcements(5)
    if not items:
        await update.message.reply_text("Hozircha e’lonlar yo‘q.", reply_markup=MAIN_KEYBOARD)
        return

    lines = ["📢 *So‘nggi e’lonlar:*\n"]
    for idx, (text, created_at) in enumerate(items, start=1):
        lines.append(f"{idx}. {text}\n   🕒 _{created_at}_")

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=MAIN_KEYBOARD,
    )


async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    day_buttons = {
        "📅 Dushanba": "dushanba",
        "📅 Seshanba": "seshanba",
        "📅 Chorshanba": "chorshanba",
        "📅 Payshanba": "payshanba",
        "📅 Juma": "juma",
    }

    if text in day_buttons:
        await send_day_schedule(update, day_buttons[text])
    elif text == "📝 Vazifalarim":
        await vazifalar(update, context)
    elif text == "⭐ Ballarim":
        await ball(update, context)
    elif text == "📢 E'lonlar":
        await elonlar(update, context)
    else:
        await update.message.reply_text(
            "Tugmani bosing yoki `/start` buyrug‘ini yuboring.",
            reply_markup=MAIN_KEYBOARD,
        )


def main():
    if not TOKEN or TOKEN == "sizning_tokeningiz":
        print("XATO: .env fayliga haqiqiy BOT_TOKEN yozilmagan!")
        return

    init_db()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jadval", jadval))
    app.add_handler(CommandHandler("qosh_dars", qosh_dars))
    app.add_handler(CommandHandler("vazifa_qosh", vazifa_qosh))
    app.add_handler(CommandHandler("vazifalar", vazifalar))
    app.add_handler(CommandHandler("ball", ball))
    app.add_handler(CommandHandler("elon_qosh", elon_qosh))
    app.add_handler(CommandHandler("elonlar", elonlar))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))

    print("Bot ishlayapti...")
    app.run_polling()


if __name__ == "__main__":
    main()
