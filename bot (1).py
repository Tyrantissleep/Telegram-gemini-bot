
import logging
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
import google.generativeai as genai

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "8434685208:AAHNEaHMGSat6SG66lHBCT7GQoV07P-mRe4")

# Google Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyBiqI89KLoYqOEYVOOzb9PC1ccs3zJ6ZN4")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

# Store chat histories per user
user_chats = {}

async def start(update: Update, context) -> None:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    user_id = user.id
    user_chats[user_id] = model.start_chat(history=[])
    await update.message.reply_html(
        f"မင်္ဂလာပါ {user.mention_html()}! \n\n"
        f"ကျွန်တော်က Gemini AI bot ပါ။ ဘာသာစကား ဘယ်နှစ်မျိုးနဲ့မဆို စကားပြောလို့ရပါတယ်။\n"
        f"ဘာသာပြန်ချင်ရင်လည်း ပြောလိုက်ပါ!\n\n"
        f"စကားပြောကြရအောင်!",
    )

async def help_command(update: Update, context) -> None:
    """Send a message when the command /help is issued."""
    await update.message.reply_text(
        "ကျွန်တော်နဲ့ ဘာမဆို စကားပြောလို့ရပါတယ်။\n\n"
        "ဘာသာပြန်ချင်ရင် - \"hello ကို မြန်မာလို ဘာသာပြန်ပေး\" လို့ ပြောလိုက်ပါ။\n"
        "/start - chat အသစ် စဖို့\n"
        "/help - အကူအညီ"
    )

async def chat_and_translate(update: Update, context) -> None:
    """Handle incoming messages with Gemini AI."""
    user_message = update.message.text
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    logger.info(f"Received message from {update.effective_user.first_name} ({chat_id}): {user_message}")

    try:
        if user_id not in user_chats:
            user_chats[user_id] = model.start_chat(history=[])

        chat = user_chats[user_id]

        prompt = (
            f"You are a friendly and helpful AI assistant. You can chat naturally in any language "
            f"and translate between languages. Always respond in the same language the user uses. "
            f"If the user writes in Myanmar/Burmese, respond in Myanmar/Burmese. "
            f"If asked to translate, provide accurate translations. "
            f"Be conversational, warm, and helpful.\n\n"
            f"User: {user_message}"
        )

        response = chat.send_message(prompt)
        gemini_response = response.text

        await update.message.reply_text(gemini_response)
        logger.info(f"Sent response to {update.effective_user.first_name} ({chat_id})")

    except Exception as e:
        logger.error(f"Error communicating with Gemini AI: {e}")
        user_chats.pop(user_id, None)
        await update.message.reply_text("တစ်ခုခု မှားသွားပါတယ်။ ထပ်စမ်းကြည့်ပါ။")

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_and_translate))

    logger.info("Bot started. Polling for updates...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
