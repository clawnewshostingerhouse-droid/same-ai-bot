import os
import asyncio
import logging

import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters


# Configuration
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-1.5-flash"
MAX_MESSAGE_LENGTH = 2000

if not TELEGRAM_TOKEN:
    raise RuntimeError("TELEGRAM_TOKEN est manquant.")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY est manquant.")


# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


# Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(MODEL_NAME)


def build_prompt(user_message: str) -> str:
    return (
        "Réponds uniquement en darija marocaine. "
        "Sois clair, naturel, utile et bref.\n\n"
        f"Message utilisateur : {user_message}"
    )


def generate_reply_sync(user_message: str) -> str:
    response = model.generate_content(build_prompt(user_message))
    text = getattr(response, "text", None)
    return text.strip() if text else "سمح ليا، ما قدرتش نجاوب دابا 😅"


async def generate_reply(user_message: str) -> str:
    return await asyncio.to_thread(generate_reply_sync, user_message)


# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "السلام عليكم أ الزعيم 👋\n"
            "أنا Same Bot.\n"
            "سولني أي حاجة وغادي نجاوبك بالدارجة المغربية."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "/start - تشغيل البوت\n"
            "/help - عرض المساعدة\n\n"
            "كتب أي رسالة وغادي نجاوبك بالدارجة."
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_message = update.message.text.strip()

    if not user_message:
        await update.message.reply_text("كتب ليا شي رسالة باش نجاوبك 😊")
        return

    if len(user_message) > MAX_MESSAGE_LENGTH:
        await update.message.reply_text("الرسالة طويلة بزاف، اختاصرها شوية 🙏")
        return

    try:
        reply = await generate_reply(user_message)
        await update.message.reply_text(reply)
    except Exception as e:
        logger.exception("Erreur pendant le traitement du message: %s", e)
        await update.message.reply_text("سمح ليا وقع شي مشكل 😅 عاود جرب")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Erreur globale: %s", context.error)


# Main
def main() -> None:
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)

    logger.info("البوت خدام...")
    app.run_polling()


if __name__ == "__main__":
    main()
