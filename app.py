import os
import re
import html
import base64
import threading
import telebot
from flask import Flask, redirect, abort

# ================= SETTINGS =================
BOT_TOKEN = os.environ.get("BOT_TOKEN")          # Render > Environment me daalein
RENDER_DOMAIN = "movies-efyp.onrender.com"       # asli domain (bina https:// aur bina / ke)
DEFAULT_CHANNEL = "NewHindiMovies_WebSeries26"   # aapka main channel (bina '@' ke)

DISPLAY_NAME = "movies_efyp_onrender_com"        # jo text upar dikhana hai
SHOW_POST_ID = False                             # True = aakhir me _69 jud jayega
MASK_TARGET = "telegram"                         # "telegram" = seedha t.me link
                                                 # "short"    = apna short link
# ============================================

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)


# ---------- WEB ROUTES ----------

# 1. Default channel ke liye sabse chhota redirect
@app.route('/<int:post_id>')
def redirect_default_tg(post_id):
    return redirect(f"https://t.me/{DEFAULT_CHANNEL}/{post_id}", code=302)


# 2. Koi bhi public Telegram channel ke liye
@app.route('/t/<channel>/<int:post_id>')
def redirect_any_tg(channel, post_id):
    return redirect(f"https://t.me/{channel}/{post_id}", code=302)


# 3. Koi bhi website URL ke liye (stateless Base64, kabhi expire nahi hoga)
@app.route('/u/<code>')
def redirect_universal(code):
    try:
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


# ---------- HELPERS ----------

def masked_link(text, url):
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(text)}</a>'


# ---------- BOT HANDLERS ----------

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(
        message,
        "👋 <b>Link Masking Bot Ready Hai!</b>\n\n"
        "Apni Telegram post ya koi bhi link bhejein. Main upar custom text aur "
        "neeche hidden link wala message bana dunga.",
        parse_mode="HTML"
    )


@bot.message_handler(func=lambda message: True)
def make_short_link(message):
    text = (message.text or "").strip()
    url_match = re.search(r'(https?://\S+)', text)

    if not url_match:
        bot.reply_to(message, "❌ Kripya ek sahi link bhejein (jo https:// se shuru ho).")
        return

    long_url = url_match.group(1)
    post_id = None

    # Check 1: Default channel ka link -> /70
    m = re.search(rf't\.me/{re.escape(DEFAULT_CHANNEL)}/(\d+)', long_url, re.IGNORECASE)
    if m:
        post_id = m.group(1)
        short_url = f"https://{RENDER_DOMAIN}/{post_id}"
    else:
        # Check 2: Koi aur public Telegram channel -> /t/channel/70
        m = re.search(r't\.me/([a-zA-Z0-9_]+)/(\d+)', long_url)
        if m and m.group(1).lower() != 'c':
            post_id = m.group(2)
            short_url = f"https://{RENDER_DOMAIN}/t/{m.group(1)}/{post_id}"
        else:
            # Check 3: Koi bhi doosri website ya private link -> Base64
            encoded = base64.urlsafe_b64encode(long_url.encode()).decode().rstrip('=')
            short_url = f"https://{RENDER_DOMAIN}/u/{encoded}"

    # Upar dikhne wala text
    if SHOW_POST_ID and post_id:
        display = f"@{DISPLAY_NAME}_{post_id}"
    else:
        display = f"@{DISPLAY_NAME}"

    # Neeche chhupa hua link
    hidden_url = short_url if MASK_TARGET == "short" else long_url

    # 1) Masked message (isko forward karein)
    bot.send_message(
        message.chat.id,
        masked_link(display, hidden_url),
        parse_mode="HTML",
        disable_web_page_preview=True
    )

    # 2) Reference ke liye plain short link
    bot.send_message(
        message.chat.id,
        f"🔗 Short link: <code>{html.escape(short_url)}</code>",
        parse_mode="HTML",
        disable_web_page_preview=True
    )


# ---------- START ----------

if __name__ == "__main__":
    threading.Thread(target=bot.infinity_polling, daemon=True).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
