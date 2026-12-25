import os
import telebot

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_ID = os.getenv("TELEGRAM_OWNER_ID")

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN missing")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    if str(message.from_user.id) != str(OWNER_ID):
        bot.reply_to(message, "⛔ Owner Only!")
        return

    bot.reply_to(
        message,
        "👑 乂𝐗𝐌𝐀𝐇𝐈 𝐁𝐀𝐁𝐘♡\n\n"
        "🤖 Telegram Control Panel\n"
        "POWERED BY MAHI 👑\n\n"
        "/menu"
    )

@bot.message_handler(commands=["menu"])
def menu(message):
    if str(message.from_user.id) != str(OWNER_ID):
        return

    bot.reply_to(
        message,
        "👑 XMAHI BABY MENU\n\n"
        "/start - Start Bot\n"
        "/menu - Command Menu\n"
        "/help - Help\n\n"
        "POWERED BY MAHI 👑"
    )

@bot.message_handler(commands=["help"])
def help_command(message):
    if str(message.from_user.id) != str(OWNER_ID):
        return

    bot.reply_to(message, "সাহায্যের জন্য Owner Control Panel ব্যবহার করুন।")

print("XMAHI BABY Telegram Bot Started!")
bot.infinity_polling()
