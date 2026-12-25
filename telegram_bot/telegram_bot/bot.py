import os
import requests
import telebot

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_ID = os.getenv("TELEGRAM_OWNER_ID")
API = os.getenv("WHATSAPP_API_URL", "").rstrip("/")
SECRET = os.getenv("CONTROL_SECRET", "")

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN missing")

bot = telebot.TeleBot(TOKEN)

def owner(message):
    return str(message.from_user.id) == str(OWNER_ID)

def api(method, path, data=None):
    return requests.request(
        method,
        API + path,
        json=data,
        headers={"x-control-secret": SECRET},
        timeout=30
    ).json()

@bot.message_handler(commands=["start", "menu", "help"])
def start(message):
    if not owner(message):
        return bot.reply_to(message, "⛔ Owner Only!")

    bot.reply_to(
        message,
        "👑 乂𝐗𝐌𝐀𝐇𝐈 𝐁𝐀𝐁𝐘♡\n"
        "POWERED BY MAHI 👑\n\n"
        "/pair 8801XXXXXXXXX\n"
        "/connect\n"
        "/status\n"
        "/send NUMBER | MESSAGE\n"
        "/disconnect"
    )

@bot.message_handler(commands=["pair"])
def pair(message):
    if not owner(message):
        return
    try:
        number = message.text.split(maxsplit=1)[1]
        result = api("POST", "/pair", {"phone": number})
        bot.reply_to(message, str(result))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=["connect"])
def connect(message):
    if not owner(message):
        return
    try:
        bot.reply_to(message, str(api("POST", "/connect")))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=["status"])
def status(message):
    if not owner(message):
        return
    try:
        result = api("GET", "/status")
        bot.reply_to(message, str(result))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=["send"])
def send(message):
    if not owner(message):
        return
    try:
        number, text = message.text.split(maxsplit=1)[1].split("|", 1)
        result = api("POST", "/send", {
            "phone": number.strip(),
            "text": text.strip()
        })
        bot.reply_to(message, str(result))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=["disconnect"])
def disconnect(message):
    if not owner(message):
        return
    try:
        bot.reply_to(message, str(api("POST", "/disconnect")))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

print("XMAHI BABY Started!")
bot.infinity_polling()
