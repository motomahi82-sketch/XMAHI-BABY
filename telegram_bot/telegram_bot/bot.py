import os
import threading
import requests
import telebot
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_ID = os.getenv("TELEGRAM_OWNER_ID")
API = os.getenv("WHATSAPP_API_URL", "").rstrip("/")
SECRET = os.getenv("CONTROL_SECRET", "")

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN missing")

bot = telebot.TeleBot(TOKEN)

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"XMAHI BABY is running!")

    def log_message(self, *args):
        pass

def start_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

def owner(message):
    return str(message.from_user.id) == str(OWNER_ID)

def api(method, path, data=None):
    if not API or not SECRET:
        raise ValueError("WhatsApp API settings missing")

    response = requests.request(
        method,
        API + path,
        json=data,
        headers={"x-control-secret": SECRET},
        timeout=30
    )
    response.raise_for_status()
    return response.json()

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
        bot.reply_to(message, str(api("POST", "/pair", {"phone": number})))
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
        bot.reply_to(message, str(api("GET", "/status")))
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

@bot.message_handler(commands=["send"])
def send(message):
    if not owner(message):
        return
    try:
        number, msg = message.text.split(maxsplit=1)[1].split("|", 1)
        result = api("POST", "/send", {
            "phone": number.strip(),
            "text": msg.strip()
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

if __name__ == "__main__":
    threading.Thread(target=start_server, daemon=True).start()
    print("XMAHI BABY Started!")
    bot.infinity_polling(skip_pending=True)
