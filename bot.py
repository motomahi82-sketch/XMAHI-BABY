
import os
import threading
import requests
import telebot

from http.server import BaseHTTPRequestHandler, HTTPServer

# ==============================
# XMAHI BABY | POWERED BY MAHI
# ==============================

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_ID = os.getenv("TELEGRAM_OWNER_ID")
API = os.getenv("WHATSAPP_API_URL", "").rstrip("/")
SECRET = os.getenv("CONTROL_SECRET", "")

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is missing")

bot = telebot.TeleBot(TOKEN)


# ==============================
# RENDER HEALTH SERVER
# ==============================

class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            b"XMAHI BABY is running! POWERED BY MAHI"
        )

    def log_message(self, *args):
        pass


def start_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


# ==============================
# OWNER SECURITY
# ==============================

def is_owner(message):
    return str(message.from_user.id) == str(OWNER_ID)


def owner_only(message):
    if not is_owner(message):
        bot.reply_to(message, "⛔ Owner Only!")
        return False
    return True


# ==============================
# WHATSAPP API
# ==============================

def whatsapp_api(method, endpoint, data=None):

    if not API:
        raise ValueError("WHATSAPP_API_URL missing")

    if not SECRET:
        raise ValueError("CONTROL_SECRET missing")

    response = requests.request(
        method,
        API + endpoint,
        json=data,
        headers={"x-control-secret": SECRET},
        timeout=30
    )

    response.raise_for_status()
    return response.json()


# ==============================
# MAIN MENU
# ==============================

MENU = """
╭━━━〔 👑 XMAHI BABY 〕━━━╮
┃
┃  POWERED BY MAHI 👑
┃
┃  🤖 WhatsApp Control Panel
┃
┃  /pair NUMBER
┃  /connect
┃  /status
┃  /send NUMBER | MESSAGE
┃  /disconnect
┃  /help
┃
╰━━━━━━━━━━━━━━━━━━━━╯
"""


@bot.message_handler(commands=["start", "menu", "help"])
def start(message):

    if not owner_only(message):
        return

    bot.reply_to(message, MENU)


# ==============================
# PAIR WHATSAPP
# ==============================

@bot.message_handler(commands=["pair"])
def pair(message):

    if not owner_only(message):
        return

    try:
        parts = message.text.split(maxsplit=1)

        if len(parts) < 2:
            return bot.reply_to(
                message,
                "ব্যবহার করো:\n/pair 8801XXXXXXXXX"
            )

        number = parts[1].strip()

        result = whatsapp_api(
            "POST",
            "/pair",
            {"phone": number}
        )

        bot.reply_to(message, str(result))

    except Exception as error:
        bot.reply_to(message, f"❌ Error: {error}")


# ==============================
# CONNECT
# ==============================

@bot.message_handler(commands=["connect"])
def connect(message):

    if not owner_only(message):
        return

    try:
        result = whatsapp_api("POST", "/connect")
        bot.reply_to(message, str(result))

    except Exception as error:
        bot.reply_to(message, f"❌ Error: {error}")


# ==============================
# STATUS
# ==============================

@bot.message_handler(commands=["status"])
def status(message):

    if not owner_only(message):
        return

    try:
        result = whatsapp_api("GET", "/status")
        bot.reply_to(message, str(result))

    except Exception as error:
        bot.reply_to(message, f"❌ Error: {error}")


# ==============================
# SEND MESSAGE
# ==============================

@bot.message_handler(commands=["send"])
def send(message):

    if not owner_only(message):
        return

    try:
        parts = message.text.split(maxsplit=1)

        if len(parts) < 2 or "|" not in parts[1]:
            return bot.reply_to(
                message,
                "ব্যবহার করো:\n/send 8801XXXXXXXXX | Hello"
            )

        number, msg = parts[1].split("|", 1)

        result = whatsapp_api(
            "POST",
            "/send",
            {
                "phone": number.strip(),
                "text": msg.strip()
            }
        )

        bot.reply_to(message, str(result))

    except Exception as error:
        bot.reply_to(message, f"❌ Error: {error}")


# ==============================
# DISCONNECT
# ==============================

@bot.message_handler(commands=["disconnect"])
def disconnect(message):

    if not owner_only(message):
        return

    try:
        result = whatsapp_api("POST", "/disconnect")
        bot.reply_to(message, str(result))

    except Exception as error:
        bot.reply_to(message, f"❌ Error: {error}")


# ==============================
# UNKNOWN COMMAND
# ==============================

@bot.message_handler(func=lambda message: True)
def unknown(message):

    if not owner_only(message):
        return

    bot.reply_to(
        message,
        "❓ Unknown command!\n/help লিখে কমান্ড দেখো।"
    )


# ==============================
# START BOT
# ==============================

if __name__ == "__main__":

    threading.Thread(
        target=start_server,
        daemon=True
    ).start()

    print("XMAHI BABY Started!")

    bot.infinity_polling(
        skip_pending=True,
        timeout=30,
        long_polling_timeout=30
    )
