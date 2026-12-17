
import re
import sqlite3
import threading
import time
from datetime import datetime
import telebot
from telebot import types

TOKEN = "BOT_TOKENINGIZNI_BU_YERGA_QOYING"
bot = telebot.TeleBot(TOKEN)

# --- 1. BAZA (SQLite) ---
conn = sqlite3.connect("hamyon.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    monthly_limit INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    type TEXT,        -- 'expense' yoki 'income'
    amount INTEGER,
    category TEXT,
    note TEXT,
    created_at TEXT
)
""")
conn.commit()

# --- 2. KATEGORIYA ANIQLASH ---
CATEGORIES = {
    "ovqat": ["tushlik", "ovqat", "non", "choy", "kofe", "osh", "somsa", "bozor", "mahsulot"],
    "yo'l": ["taksi", "avtobus", "metro", "benzin", "yo'l", "marshrutka", "yan", "yandex"],
    "o'qish": ["kitob", "kurs", "dars", "daftar", "ruchka", "o'qish", "to'lov"],
    "ko'ngilochar": ["kino", "o'yin", "sayr", "kafe", "sovg'a"]
}

def detect_category(note: str) -> str:
    text = note.lower()
    for cat, keywords in CATEGORIES.items():
        if any(word in text for word in keywords):
            return cat
    return "boshqa"

def current_month_str() -> str:
    return datetime.now().strftime("%Y-%m")

def format_sum(num: int) -> str:
    return f"{num:,}".replace(",", " ")

# --- 3. BUYRUQLAR ---
@bot.message_handler(commands=["start"])
def cmd_start(message):
    uid = message.from_user.id
    cursor.execute("INSERT OR IGNORE INTO users (user_id, monthly_limit) VALUES (?, 0)", (uid,))
    conn.commit()

    bot.send_message(
        message.chat.id,
        "Salom! Men Cho‘ntak hisobchisi botiman.\n\n"
        "Xarajat yozish uchun shunchaki yozing:\n"
        "• `15000 tushlik`\n"
        "• `25000 taksi`\n\n"
        "Kirim yozish uchun + bilan boshlang:\n"
        "• `+200000 stipendiya`\n\n"
        "Buyruqlar:\n"
        "/hisobot — joriy oy hisoboti\n"
        "/limit 600000 — oylik limit o‘rnatish\n"
        "/ochir — oxirgi yozuvni o‘chirish",
        parse_mode="Markdown"
    )

@bot.message_handler(commands=["limit"])
def cmd_limit(message):
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "Foydalanish: /limit 600000", parse_mode="Markdown")
        return

    limit_val = int(parts[1])
    uid = message.from_user.id
    cursor.execute("INSERT OR IGNORE INTO users (user_id, monthly_limit) VALUES (?, ?)", (uid, limit_val))
    cursor.execute("UPDATE users SET monthly_limit = ? WHERE user_id = ?", (limit_val, uid))
    conn.commit()

    bot.reply_to(message, f"Oylik limit {format_sum(limit_val)} so‘m qilib belgilandi.", parse_mode="Markdown")

@bot.message_handler(commands=["ochir"])
def cmd_delete_last(message):
    uid = message.from_user.id
    cursor.execute("SELECT id, type, amount, category, note FROM transactions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (uid,))
    row = cursor.fetchone()
    if not row:
        bot.reply_to(message, "O‘chirish uchun yozuv topilmadi.")
        return

    tx_id, tx_type, amount, cat, note = row
    cursor.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, uid))
    conn.commit()
    bot.reply_to(message, f"O‘chirildi: {format_sum(amount)} so‘m ({cat} — {note})")

@bot.message_handler(commands=["hisobot"])
def cmd_report(message):
    uid = message.from_user.id
    month = current_month_str()

    cursor.execute(
        "SELECT category, SUM(amount) FROM transactions WHERE user_id = ? AND type = 'expense' AND created_at LIKE ? GROUP BY category",
        (uid, f"{month}%")
    )
    exp_rows = cursor.fetchall()
    total_expense = sum(r[1] for r in exp_rows) if exp_rows else 0

    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'income' AND created_at LIKE ?",
        (uid, f"{month}%")
    )
    inc_row = cursor.fetchone()
    total_income = inc_row[0] if inc_row and inc_row[0] else 0
