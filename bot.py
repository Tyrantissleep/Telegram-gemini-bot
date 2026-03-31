
import logging
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from openai import OpenAI

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram Bot Token from environment variable or direct input
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

# OpenAI client for Gemini AI
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
GEMINI_MODEL = "gemini-2.5-flash"

async def start(update: Update, context) -> None:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}! I'm a Gemini-powered bot. I can chat with you and translate languages. Try sending me a message!",
    )

async def help_command(update: Update, context) -> None:
    """Send a message when the command /help is issued."""
    await update.message.reply_text("Send me a message, and I'll respond using Gemini AI. I can also try to translate if you ask me to!")

async def chat_and_translate(update: Update, context) -> None:
    """Handle incoming messages, chat with Gemini AI, and translate if requested."""
    user_message = update.message.text
    chat_id = update.effective_chat.id

    logger.info(f"Received message from {update.effective_user.first_name} ({chat_id}): {user_message}")

    try:
        # Prepare the prompt for Gemini AI
        prompt = f"You are a helpful AI assistant that can chat naturally and translate languages. Respond to the following message. If the user asks for translation, provide it. User: {user_message}"

        response = client.chat.completions.create(
            model=GEMINI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        gemini_response = response.choices[0].message.content
        await update.message.reply_text(gemini_response)
        logger.info(f"Sent response to {update.effective_user.first_name} ({chat_id}): {gemini_response}")

    except Exception as e:
        logger.error(f"Error communicating with Gemini AI: {e}")
        await update.message.reply_text("Sorry, I'm having trouble communicating with Gemini AI right now. Please try again later.")

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_and_translate))

    # Run the bot until the user presses Ctrl-C or the process receives SIGINT, SIGTERM or SIGABRT
    logger.info("Bot started. Polling for updates...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
