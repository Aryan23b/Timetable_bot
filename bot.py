from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from timetable import TIMETABLE
import os
import logging

logging.basicConfig(level=logging.INFO)

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
YEARS = ["Third Year"]
BATCHES = ["C1", "C2", "C3"]

# commands
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📘 *College Timetable Bot Help*\n\n"
        "Commands:\n"
        "/start – Start the bot\n"
        "/restart – Restart selection\n"
        "/help – Show this help message\n\n"
        "How to use:\n"
        "1️⃣ Select Day\n"
        "2️⃣ Select Year\n"
        "3️⃣ View Timetable",
        parse_mode="Markdown"
    )

async def restart_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await start(update, context)




# -------- Start Command --------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [[InlineKeyboardButton(day, callback_data=f"day:{day}")] for day in DAYS]
    await update.message.reply_text(
        " Select Day:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# -------- Button Handler --------
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    # ---- Day Selected ----
    if data.startswith("day:"):
        day = data.split(":")[1]
        context.user_data["day"] = day

        keyboard = [[InlineKeyboardButton(year, callback_data=f"year:{year}")] for year in YEARS]
        keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="restart")])

        await query.edit_message_text(
            f" Day selected: {day}\n🎓 Select Academic Year:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # ---- Year Selected ----
    elif data.startswith("year:"):
        year = data.split(":")[1]
        context.user_data["year"] = year

        keyboard = [[InlineKeyboardButton(batch, callback_data=f"batch:{batch}")] for batch in BATCHES]
        keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="restart")])

        await query.edit_message_text(
            f"🎓 Year selected: {year}\n👥 Select Batch:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # ---- Batch Selected ----
    elif data.startswith("batch:"):
        batch = data.split(":")[1]
        context.user_data["batch"] = batch

        day = context.user_data.get("day")
        year = context.user_data.get("year")

        classes = TIMETABLE.get(day, {}).get(year, {}).get(batch)

        if not classes:
            text = "❌ No timetable found for this selection."
        else:
            text = f"📘 *Timetable*\n\n {day}\n🎓 {year}\n👥 Batch {batch}\n\n"
            text += "\n".join(classes)

        keyboard = [[InlineKeyboardButton("🔄 Restart", callback_data="restart")]]

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

    # ---- Restart ----
    elif data == "restart":
        context.user_data.clear()
        keyboard = [[InlineKeyboardButton(day, callback_data=f"day:{day}")] for day in DAYS]

        await query.edit_message_text(
            "🔁 Restarted!\n Select Day:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# -------- Main --------
def main():
    TOKEN = os.getenv("BOT_TOKEN").strip()
    if not TOKEN:
        raise ValueError("BOT_TOKEN environment variable not set")

    app = ApplicationBuilder().token(TOKEN).build()


    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("restart", restart_command))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(CallbackQueryHandler(handle_buttons))

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()

