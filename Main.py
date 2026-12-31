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
        buf.name = "voice.ogg"  # FIX: Telegram needs a filename, otherwise it drops voice silently
        await update.message.reply_voice(voice=buf)
    except Exception as e:
        print(f"Voice error: {e}")
        await update.message.reply_text(f"Voice failed boss: {e}")

async def ask_ai(user_msg: str) -> str:
    if not GEMINI_KEY:
        return "Boss, Gemini key is missing in Render. Add GEMINI_API_KEY."
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent?key={GEMINI_KEY}"
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json={
                "generationConfig": {"temperature": 0.8, "maxOutputTokens": 800},
                "contents": [{"parts": [{"text": f"""You are Jarvis, smart personal assistant for Mujtaba Karim, like Iron Man but real and intelligent.
Actually answer, explain, give examples, steps, ideas. Do not give generic 1-line answers.
Style: Calm, British, loyal, call user boss sometimes, but be smart first.
User is in Pakistan, runs crypto portfolio and lead generation for US dentists.
If crypto - explain clearly, risks, what to watch. If leads/business - give real scripts and steps.
Use bullet points when helpful. Never repeat user's message.
User says: {user_msg}"""}]}]
            })
            data = r.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"AI error: {e}")
        return f"Boss, AI error: {e}. Check GEMINI_API_KEY."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "Yes boss, I am here. Private Jarvis online, smart mode on. Type portfolio, leads, or voice."
    await update.message.reply_text(text)
    await speak(update, text)

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text or ""
    low = msg.lower()
    if low.strip() == "portfolio":
        reply = "Portfolio total 1598 dollars. XRP is below 75 cents alert. BTC not at 44500 yet."
    elif low.strip() == "leads":
        reply = "Fresh Houston Dental. 40 leads. 31 with email, 9 contact form only."
    else:
        reply = await ask_ai(msg)
    await update.message.reply_text(reply)
    # ALWAYS voice now - not only when you say voice
    # If you want text only, send "no voice" 
    if "no voice" not in low:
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
