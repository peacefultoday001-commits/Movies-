import os
import re
import base64
import telebot
from flask import Flask, redirect, abort

# --- APNI DETAILS YAHAN DALEIN ---
BOT_TOKEN = "9207988651:AAFFxxvcOIluIqs49YNm1Gv9-EOHFaPPDJo"
RENDER_DOMAIN = "movies-efyp.onrender.com"         # Bina 'https://' aur bina '/' ke
DEFAULT_CHANNEL = "NewHindiMovies_WebSeries26"  # Aapka main channel (sabse chhote link ke liye)
# ----------------------------------

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# 1. Sabse Chhota Redirect (Default Channel ke liye: https://domain.com)
@app.route('/<int:post_id>')
def redirect_default_tg(post_id):
    return redirect(f"https://t.me{DEFAULT_CHANNEL}/{post_id}", code=302)

# 2. Kisi Bhi Public Telegram Channel ke liye: https://domain.com
@app.route('/t/<channel>/<int:post_id>')
def redirect_any_tg(channel, post_id):
    return redirect(f"https://t.me{channel}/{post_id}", code=302)

# 3. Kisi Bhi Website URL ke liye (Stateless Base64 - Kabhi Expire Nahi Hoga)
@app.route('/u/<code>')
def redirect_universal(code):
    try:
        # Padding wapas jod kar original URL decode karna
        padded = code + '=' * (-len(code) % 4)
        original_url = base64.urlsafe_b64decode(padded.encode()).decode()
        if original_url.startswith(('http://', 'https://')):
            return redirect(original_url, code=302)
    except Exception:
        pass
    return abort(404, description="Invalid Link")

@app.route('/')
def home():
    return "Lifetime Stateless Shortener is Active!"

# 4. Telegram Bot Handler
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(
        message,
        "👋 **Lifetime Short Link Bot Ready Hai!**\n\n"
        "Koi bhi Telegram post link ya website URL bhejein. Yeh bina kisi third-party site ke aapke apne server par **lifetime permanent** short link banayega.",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda message: True)
def make_short_link(message):
    text = (message.text or "").strip()
    url_match = re.search(r'(https?://\S+)', text)
    
    if not url_match:
        bot.reply_to(message, "❌ Kripya ek sahi link bhejein (jo `https://` se shuru ho).")
        return

    long_url = url_match.group(1)

    # Check 1: Kya yeh aapke default channel ka link hai? -> Sabse chhota link (/71)
    default_match = re.search(rf't\.me/{re.escape(DEFAULT_CHANNEL)}/(\d+)', long_url, re.IGNORECASE)
    if default_match:
        post_id = default_match.group(1)
        short_url = f"https://{RENDER_DOMAIN}/{post_id}"
        bot.reply_to(message, f"✅ **Ultra-Short Permanent Link:**\n`{short_url}`", parse_mode="Markdown")
        return

    # Check 2: Kya yeh kisi aur public Telegram channel ka link hai? -> (/t/channel/71)
    any_tg_match = re.search(r't\.me/([a-zA-Z0-9_]+)/(\d+)', long_url)
    if any_tg_match and any_tg_match.group(1).lower() != 'c':
        channel, post_id = any_tg_match.group(1), any_tg_match.group(2)
        short_url = f"https://{RENDER_DOMAIN}/t/{channel}/{post_id}"
        bot.reply_to(message, f"✅ **Telegram Short Link:**\n`{short_url}`", parse_mode="Markdown")
        return

    # Check 3: Koi bhi doosri website ya private link -> Base64 encoded permanent link
    encoded = base64.urlsafe_b64encode(long_url.encode()).decode().rstrip('=')
    short_url = f"https://{RENDER_DOMAIN}/u/{encoded}"
    bot.reply_to(message, f"✅ **Permanent Short Link:**\n`{short_url}`", parse_mode="Markdown")

if __name__ == "__main__":
    import threading
    threading.Thread(target=bot.infinity_polling).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
