import os
import re
import telebot
from flask import Flask, redirect

# --- APNI DETAILS YAHAN DALEIN ---
BOT_TOKEN = "9207988651:AAFFxxvcOIluIqs49YNm1Gv9-EOHFaPPDJo"
CHANNEL_USERNAME = "NewHindiMovies_WebSeries26"  # Bina '@' ke likhein
RENDER_DOMAIN = "movies-efyp.onrender.com"      # Bina 'https://' ke likhein
# ----------------------------------

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# 1. Redirect System (Jab koi link par click karega)
@app.route('/<post_id>')
def redirect_to_tg(post_id):
    return redirect(f"https://t.me{CHANNEL_USERNAME}/{post_id}", code=302)

@app.route('/')
def home():
    return "Bot is Running 24/7!"

# 2. Telegram Bot System (Jab aap Telegram Post ka URL bhejenge)
@bot.message_handler(func=lambda message: True)
def handle_link(message):
    text = (message.text or "").strip()
    
    # Telegram post URL se aakhiri number (post_id) nikalne ke liye
    match = re.search(r't\.me/(?:c/\d+/|[a-zA-Z0-9_]+/)(\d+)', text)
    
    if match:
        post_id = match.group(1)
        
        # Masked Link Format (@ wala style - bilkul pehle jaisa)
        masked_link = f"https://instagram.com@{RENDER_DOMAIN}/{post_id}"
        normal_link = f"https://{RENDER_DOMAIN}/{post_id}"
        
        reply_text = (
            f"✅ **Aapka Link Taiyar Hai!**\n\n"
            f"🔹 **Masked Link (FB/Insta Comment ke liye):**\n`{masked_link}`\n\n"
            f"🔹 **Direct Short Link:**\n`{normal_link}`"
        )
        bot.reply_to(message, reply_text, parse_mode="Markdown")
    else:
        bot.reply_to(
            message, 
            "Kripya apne Telegram channel ki post ka link bhejein.\n(Jaise: `https://t.me`)", 
            parse_mode="Markdown"
        )

if __name__ == "__main__":
    import threading
    threading.Thread(target=bot.infinity_polling).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
