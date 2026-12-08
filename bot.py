import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    base=os.getenv("PUBLIC_BASE_URL","http://127.0.0.1:8000").rstrip("/")
    keyboard=[[InlineKeyboardButton("📝 Anketani to'ldirish",url=base)]]
    await update.message.reply_text(
        "ANDIJON ECO LINE — ishga qabul qilish anketasi.\n"
        "Anketani quyidagi tugma orqali ochib, barcha bo'limlarni to'ldiring. "
        "Yuborilgach, sizga anketa raqami ko'rsatiladi.",
        reply_markup=InlineKeyboardMarkup(keyboard))
def main():
    token=os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN .env faylida kiritilmagan")
    app=Application.builder().token(token).build()
    app.add_handler(CommandHandler("start",start))
    app.run_polling()
if __name__=="__main__": main()
