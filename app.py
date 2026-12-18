import os
import telebot
from flask import Flask, redirect

# --- APNI DETAILS YAHAN DALEIN ---
BOT_TOKEN = "9207988651:AAFFxxvcOIluIqs49YNm1Gv9-EOHFaPPDJo"
CHANNEL_USERNAME = "NewHindiMovies_WebSeries26"  # Bina '@' ke likhein
RENDER_DOMAIN = "https://movies-efyp.onrender.com"      # Step 3 ke baad yahan update karein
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

# 2. Telegram Bot System (Jab aap post forward karenge)
@bot.message_handler(func=lambda message: True)
def handle_forward(message):
    if message.forward_from_chat and message.forward_from_chat.username == CHANNEL_USERNAME:
        post_id = message.forward_from_message_id
        # Masked Link Format (@ wala style)
        masked_link = f"https://instagram.com@{RENDER_DOMAIN}/{post_id}"
        normal_link = f"https://{RENDER_DOMAIN}/{post_id}"
        
        reply_text = (
            f"✅ **Aapka Link Taiyar Hai!**\n\n"
            f"🔹 **Masked Link (FB/Insta Comment ke liye):**\n`{masked_link}`\n\n"
            f"🔹 **Direct Short Link:**\n`{normal_link}`"
        )
        bot.reply_to(message, reply_text, parse_mode="Markdown")
    else:
        bot.reply_to(message, "Kripya apne channel ki koi post yahan forward karein.")

if __name__ == "__main__":
    import threading
    threading.Thread(target=bot.infinity_polling).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
