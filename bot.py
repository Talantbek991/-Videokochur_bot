import logging, os, asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters
import yt_dlp

BOT_TOKEN = "8671461170:AAHW6XVL0F0fOfOXfTzzLyT4vKCKkA2lxFk"

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Привет! Отправь ссылку с YouTube, Instagram или TikTok!")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if not url.startswith("http"):
        await update.message.reply_text("❌ Отправь ссылку на видео.")
        return
    msg = await update.message.reply_text("⏳ Скачиваю...")
    try:
        output_path = f"video_{update.message.message_id}.mp4"
        ydl_opts = {'format': 'best[filesize<50M]/best', 'outtmpl': output_path, 'quiet': True}
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: [yt_dlp.YoutubeDL(ydl_opts).download([url])])
        if os.path.exists(output_path):
            await msg.edit_text("📤 Отправляю...")
            with open(output_path, 'rb') as f:
                await update.message.reply_video(video=f)
            await msg.delete()
            os.remove(output_path)
        else:
            await msg.edit_text("❌ Не удалось скачать.")
    except Exception as e:
        await msg.edit_text(f"❌ Ошибка: {str(e)}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    print("🤖 Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
