import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Yes boss, I'm here. Private Jarvis online. 👊\nSay: portfolio, XRP, BTC, or wake me")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "portfolio" in text:
        await update.message.reply_text("Checking portfolio boss... XRP 1215 @ $0.75, BTC 0.0026, Total ~$1460")
    elif "xrp" in text:
        await update.message.reply_text("XRP is at ~$0.75, holding above your $0.75 line boss.")
    elif "wake" in text:
        await update.message.reply_text("I'm awake boss, what do you need?")
    else:
        await update.message.reply_text(f"Got it boss: {update.message.text} - I'm learning, full brain coming soon.")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
app.run_polling()
