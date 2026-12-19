import sqlite3
import re
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

BOT_TOKEN = "9287467681:AAHmuorE67ViOS7mkbaV3GlUHcRZaxVbxDk"
ADMIN_IDS = [8458701734]

LINK_REPORT_SCAM = "https://t.me/bazasecrets/4"
LINK_PROOFS = "https://t.me/profsscam"
LINK_GUARANTS = "https://t.me/bazasecrets/7/8"
LINK_COMMUNITY = "https://t.me/bazasecrets"
LINK_STARS_BOT = "https://t.me/sh1neestars_bot"

FILE_SCAM = "CA139286-A609-4FDD-9E5F-56493A8DF529.jpeg"
FILE_CLEAN = "69AF9629-DBFB-4FE9-BAE6-925CA615C00D.jpeg"
FILE_GARANT = "4DBA0D50-828A-4607-84D8-B1A393980D9F.jpeg"

WELCOME_TEXT = (
    "👋 <b>Добро пожаловать в Базу Тайн 🕵️</b>\n\n"
    "🛡 Здесь пользователи сливают мошенников, а база помогает не попасться на скам (NFT, крипта, игры, гаранты).\n\n"
    "🤖 <b>Что умеет бот:</b>\n\n"
    "• 🔎 /check @username — проверить пользователя\n"
    "• 👤 /me — проверить себя\n"
    "• 🆔 /id — проверить по числовому ID\n"
    "• 🚨 Добавить скамера в базу (для админов)\n\n"
    "🥇 База Тайн — общая база, созданная сообществом для сообщества.\n\n"
    "Нажимай кнопки ниже и начинай 🚀"
)

def init_db():
    conn = sqlite3.connect("scam.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scammers (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            reason TEXT,
            proof TEXT,
            status TEXT DEFAULT 'scam',
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def add_user(user_id, username, reason, proof, status="scam"):
    conn = sqlite3.connect("scam.db")
    conn.execute(
        "INSERT OR REPLACE INTO scammers (user_id, username, reason, proof, status) VALUES (?, ?, ?, ?, ?)",
        (user_id, username, reason, proof, status)
    )
    conn.commit()
    conn.close()

def find_by_id(user_id):
    conn = sqlite3.connect("scam.db")
    row = conn.execute(
        "SELECT user_id, username, reason, proof, status FROM scammers WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return row

def find_by_username(username):
    conn = sqlite3.connect("scam.db")
    row = conn.execute(
        "SELECT user_id, username, reason, proof, status FROM scammers WHERE LOWER(username) = LOWER(?)",
        (username.lstrip("@"),)
    ).fetchone()
    conn.close()
    return row

async def send_status_card(update: Update, row):
    user_id, username, reason, proof, status = row

    if status == "garant":
        photo_file = FILE_GARANT
        caption = (
            f"👑 <b>Гарант этой базы, можете смело доверять!</b>\n\n"
            f"👤 Пользователь: @{username}\n"
            f"🆔 id: <code>{user_id}</code>\n\n"
            f"💬 Его отзывы: {proof}\n\n"
            f"⚜️ База Тайн ⚜️"
        )
        review_url = proof if proof.startswith("http") else f"https://t.me/{proof.lstrip('@')}"
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🆔 Ссылка на Профиль", url=f"tg://user?id={user_id}")],
            [InlineKeyboardButton("💬 Отзывы гаранта", url=review_url)],
            [InlineKeyboardButton("🚨 Слить Скамера", url=LINK_REPORT_SCAM)],
            [InlineKeyboardButton("⭐ Купить звёзды", url=LINK_STARS_BOT)],
        ])
    else:
        photo_file = FILE_SCAM
        caption = (
            f"🕵️ <b>Скамер</b> 🕵️\n\n"
            f"👤 Пользователь: @{username}\n"
            f"🆔 id: <code>{user_id}</code>\n\n"
            f"📎 Причина: {reason}\n"
            f"🔗 Пруфы: {proof}\n\n"
            f"⚜️ База Тайн ⚜️"
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🆔 Ссылка на Профиль", url=f"tg://user?id={user_id}")],
            [InlineKeyboardButton("🚨 Слить Скамера", url=LINK_REPORT_SCAM)],
            [InlineKeyboardButton("✅ Список Гарантов", url=LINK_GUARANTS)],
            [InlineKeyboardButton("💬 Добавить Чаты", url=LINK_COMMUNITY)],
        ])

    try:
        with open(photo_file, "rb") as photo:
            await update.message.reply_photo(
                photo=photo, caption=caption, parse_mode="HTML", reply_markup=keyboard
            )
    except FileNotFoundError:
        await update.message.reply_text(caption, parse_mode="HTML", reply_markup=keyboard)

async def send_clean_card(update: Update, name):
    caption = (
        f"✅ <b>Чистый пользователь</b> ✅\n\n"
        f"👤 {name}\n\n"
        f"В базе не найден.\n"
        f"⚜️ База Тайн ⚜️"
    )
    try:
        with open(FILE_CLEAN, "rb") as photo:
            await update.message.reply_photo(photo=photo, caption=caption, parse_mode="HTML")
    except FileNotFoundError:
        await update.message.reply_text(caption, parse_mode="HTML")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔎 Проверить юзера", callback_data="check")],
        [InlineKeyboardButton("👤 Проверка вас", callback_data="me")],
        [InlineKeyboardButton("🆔 Проверить ID", callback_data="id")],
        [InlineKeyboardButton("🚨 Слить скамера", url=LINK_REPORT_SCAM)],
        [InlineKeyboardButton("⭐ Купить звёзды", url=LINK_STARS_BOT)],
    ])
    await update.message.reply_text(WELCOME_TEXT, parse_mode="HTML", reply_markup=keyboard)

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        u = update.message.reply_to_message.from_user
        row = find_by_id(u.id)
        if row:
            await send_status_card(update, row)
        else:
            await send_clean_card(update, f"@{u.username or u.first_name}")
        return

    if not context.args:
        await update.message.reply_text("❌ Укажи @username или ответь на сообщение")
        return

    arg = context.args[0].strip()
    row = find_by_id(int(arg)) if re.fullmatch(r"\d+", arg) else find_by_username(arg)
    if row:
        await send_status_card(update, row)
    else:
        clean = arg if arg.startswith("@") else "@" + arg
        await send_clean_card(update, clean)

async def me(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    row = find_by_id(u.id)
    if row:
        await send_status_card(update, row)
    else:
        await send_clean_card(update, f"@{u.username or u.first_name}")

async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🆔 Отправь числовой ID пользователя (например: 2025257353)")

async def on_id_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not re.fullmatch(r"\d+", text):
        return
    row = find_by_id(int(text))
    if row:
        await send_status_card(update, row)
    else:
        await send_clean_card(update, f"ID {text}")

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        target = update.message.reply_to_message.from_user
        user_id = target.id
        username = target.username or target.first_name
        reason = " ".join(context.args) if context.args else "не указана"
        m = re.search(r"https?://\S+", reason)
        proof = m.group(0) if m else "нет"
        if m:
            reason = reason.replace(m.group(0), "").strip(" |")
        add_user(user_id, username, reason, proof, "scam")
        return await confirm_added(update, user_id, username, reason)

    if len(context.args) < 2:
        await update.message.reply_text(
            "Использование:\n/add @username причина [ссылка]\n"
            "или ответь на сообщение командой /add причина\n"
            "Для гаранта: /add garant @username @отзывы"
        )
        return

    status = "scam"
    args = context.args
    if args[0].lower() == "garant":
        status = "garant"
        args = args[1:]
        if len(args) < 2:
            await update.message.reply_text("Использование: /add garant @username @отзывы")
            return

    raw_username = args[0].lstrip("@")
    reason = " ".join(args[1:])
    try:
        chat = await context.bot.get_chat(f"@{raw_username}")
        user_id = chat.id
        username = chat.username or raw_username
    except Exception:
        await update.message.reply_text(f"❌ Не удалось найти @{raw_username}")
        return

    m = re.search(r"https?://\S+", reason)
    proof = m.group(0) if m else "нет"
    if m:
        reason = reason.replace(m.group(0), "").strip(" |")

    add_user(user_id, username, reason, proof, status)
    await confirm_added(update, user_id, username, reason, status)

async def confirm_added(update: Update, user_id, username, reason, status="scam"):
    if status == "garant":
        text = (
            f"🟢 <b>Пользователь добавлен в базу, теперь он является Гарантом</b>\n"
            f"👑 <b>@{username}</b>\n"
            f"🆔 <code>{user_id}</code>\n"
            f"📎 1. {reason}"
        )
    else:
        text = (
            f"🔴 <b>Пользователь добавлен в базу, теперь он является Скамером</b>\n"
            f"🔞 <b>@{username}</b>\n"
            f"🆔 <code>{user_id}</code>\n"
            f"📎 1. {reason}"
        )
    await update.message.reply_text(text, parse_mode="HTML")

async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Использование: /remove <user_id>")
        return
    conn = sqlite3.connect("scam.db")
    cur = conn.execute("DELETE FROM scammers WHERE user_id = ?", (int(context.args[0]),))
    conn.commit()
    conn.close()
    await update.message.reply_text("✅ Удалён" if cur.rowcount else "❌ Не найден")

async def list_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    conn = sqlite3.connect("scam.db")
    rows = conn.execute("SELECT user_id, username, status, reason FROM scammers").fetchall()
    conn.close()
    if not rows:
        await update.message.reply_text("База пуста")
        return
    lines = []
    for uid, un, st, r in rows[:50]:
        emoji = "👑" if st == "garant" else "🔴"
        lines.append(f"{emoji} <code>{uid}</code> @{un} — {r}")
    more = f"\n...и ещё {len(rows)-50}" if len(rows) > 50 else ""
    await update.message.reply_text("📋 <b>База:</b>\n\n" + "\n".join(lines) + more, parse_mode="HTML")

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "check":
        await q.message.reply_text("🔎 Отправь /check @username или ответь на сообщение с /check")
    elif q.data == "me":
        await me(update, context)
    elif q.data == "id":
        await q.message.reply_text("🆔 Отправь /id и затем числовой ID")

async def post_init(app):
    await app.bot.set_my_commands([
        BotCommand("start", "Старт"),
        BotCommand("check", "Проверка (добавьте юзер)"),
        BotCommand("me", "Проверка вас"),
        BotCommand("id", "Проверить id"),
    ])

if __name__ == "__main__":
    init_db()
    app = ApplicationBuilder().token(BOT_TOKEN).post_init(post_init).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CommandHandler("me", me))
    app.add_handler(CommandHandler("id", id_cmd))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("remove", remove))
    app.add_handler(CommandHandler("list", list_all))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_id_text))

    app.run_polling()
