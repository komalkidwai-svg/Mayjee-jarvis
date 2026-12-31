import os, threading, io
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import edge_tts
import httpx

TOKEN = os.environ.get("TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Jarvis is online boss"

async def speak(update: Update, text: str):
    try:
        communicate = edge_tts.Communicate(text, voice="en-GB-RyanNeural", rate="-5%")
        buf = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                buf.write(chunk["data"])
        buf.seek(0)
        await update.message.reply_voice(voice=buf)
    except Exception as e:
        print(f"Voice error: {e}")

async def ask_ai(user_msg: str) -> str:
    if not GEMINI_KEY:
        return "Understood boss, noted. What next?"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, json={
                "contents": [{"parts": [{"text": f"You are Jarvis, private assistant to boss Mujtaba. Speak like Iron Man Jarvis: calm, British, short, loyal, call user boss. Keep replies under 60 words. Never repeat user's message. User says: {user_msg}"}]}]
            })
            data = r.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"AI error: {e}")
        return "Understood boss, noted. What next?"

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
        reply = await ask_ai(msg)
    await update.message.reply_text(reply)
    if "voice" in low or "speak" in low or "say it" in low:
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
