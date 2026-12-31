import os, threading, io
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from gtts import gTTS

TOKEN = os.environ.get("TOKEN")
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Jarvis is online boss"

async def speak(update: Update, text: str):
    try:
        tts = gTTS(text=text, lang='en', slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        await update.message.reply_voice(voice=buf)
    except:
        await update.message.reply_text(text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "Yes boss, I am here. Private Jarvis online, with voice. Type portfolio, leads, or voice."
    await update.message.reply_text(text)
    await speak(update, text)

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text or ""
    low = msg.lower()
    if "portfolio" in low:
        reply = "Portfolio total 1598 dollars. XRP is below 75 cents alert. BTC not at 44500 yet."
    elif "leads" in low:
        reply = "Fresh Houston Dental. 40 leads. 31 with email, 9 contact form only."
    elif "xrp" in low:
        reply = "XRP is at 74 cents, below your 75 cents alert line."
    elif "btc" in low:
        reply = "BTC is around 49 thousand, your buy target 44 thousand 500 not hit yet."
    elif "wake" in low:
        reply = "I am awake boss, what do you need?"
    else:
        reply = f"Got it boss: {msg}"
    await update.message.reply_text(reply)
    if "voice" in low or "speak" in low:
        await speak(update, reply)

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.run_polling(drop_pending_updates=True)
