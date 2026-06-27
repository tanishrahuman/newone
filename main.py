import asyncio
import os
import logging
from threading import Thread
from flask import Flask

from telethon import TelegramClient, events
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ================= CONFIG =================
API_ID =           # <-- PUT YOUR API ID
API_HASH = ""   # <-- PUT YOUR API HASH
BOT_TOKEN = ""  # <-- BOT TOKEN
OWNER_ID =      # <-- YOUR TELEGRAM USER ID

running = True

# ================= LOGGING =================
logging.basicConfig(
    filename="bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

# ================= FLASK DASHBOARD =================
app = Flask(__name__)

@app.route("/")
def home():
    return f"<h2>Bot Status: {'RUNNING' if running else 'STOPPED'}</h2>"

def run_dashboard():
    app.run(host="0.0.0.0", port=5000)

# ================= TELEGRAM BOT COMMANDS =================
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running
    if update.effective_user.id == OWNER_ID:
        running = True
        await update.message.reply_text("✅ System Started")

async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running
    if update.effective_user.id == OWNER_ID:
        running = False
        await update.message.reply_text("⛔ System Stopped")

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Running: {running}")

# ================= MAIN =================
async def main():

    print("🚀 Starting system...")

    # IMPORTANT: create inside event loop (fix for Python 3.14)
    client = TelegramClient("session", API_ID, API_HASH)

    @client.on(events.NewMessage)
    async def handler(event):
        global running
        if not running:
            return

        msg = event.message

        # only self-destruct media
        if not msg.media or not getattr(msg.media, "ttl_seconds", None):
            return

        try:
            file_path = await client.download_media(msg)

            await client.send_file(
                "me",
                file_path,
                caption="🔥 Saved Self-Destruct Media"
            )

            if file_path and os.path.exists(file_path):
                os.remove(file_path)

            logging.info("Media saved")

        except Exception as e:
            logging.error(f"Error: {e}")

    # start telethon
    await client.start()
    print("✅ Telethon Started")

    await client.send_message("me", "✅ Bot Started Successfully")

    # telegram bot (IMPORTANT FIXED MODE)
    bot = ApplicationBuilder().token(BOT_TOKEN).build()

    bot.add_handler(CommandHandler("start", start_cmd))
    bot.add_handler(CommandHandler("stop", stop_cmd))
    bot.add_handler(CommandHandler("status", status_cmd))

    await bot.initialize()
    await bot.start()
    await bot.updater.start_polling()

    print("✅ Bot Control Started")

    # dashboard
    Thread(target=run_dashboard, daemon=True).start()

    # keep alive
    await client.run_until_disconnected()

# ================= RUN =================
if __name__ == "__main__":
    asyncio.run(main())