
import os
import threading
import http.server
import socketserver
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from groq import Groq
from gtts import gTTS
import tempfile

TOKEN = os.environ.get('TOKEN')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

client = Groq(api_key=GROQ_API_KEY)

def iniciar_servidor():
    handler = http.server.BaseHTTPRequestHandler
    with socketserver.TCPServer(("", 10000), handler) as httpd:
        httpd.serve_forever()

threading.Thread(target=iniciar_servidor, daemon=True).start()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hola, soy tu asistente con IA\n\n"
        "💬 Escríbeme cualquier pregunta\n"
        "🎤 O envíame un mensaje de voz"
    )

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    await update.message.reply_text("⏳ Pensando...")

    respuesta = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": texto}]
    )

    reply = respuesta.choices[0].message.content

    tts = gTTS(text=reply, lang='es')
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
        tts.save(f.name)
        await update.message.reply_text(reply)
        await update.message.reply_voice(voice=open(f.name, 'rb'))

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))
print("Bot IA funcionando...")
app.run_polling()
