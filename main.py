import telebot
import yt_dlp
import os
import time
import threading
import http.server
import socketserver

def run_server():
    port = int(os.environ.get("PORT", 8080))
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        httpd.serve_forever()

threading.Thread(target=run_server, daemon=True).start()

TOKEN = '8729338125:AAERrhNtgVaQHFLPxsmSZtNvvB2fo5EpuNg'
bot = telebot.TeleBot(TOKEN)

if not os.path.exists('downloads'):
    os.makedirs('downloads')


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id,
                     "Привіт! Кинь мені посилання на YouTube або TikTok, і я спробую його завантажити.")


@bot.message_handler(func=lambda message: True)
def handle_link(message):
    url = message.text

    if not url.startswith('http'):
        bot.send_message(message.chat.id, "Це не посилання, залупа! Скинь нормальний лінк.")
        return

    msg = bot.send_message(message.chat.id, "Починаю завантаження... Це може зайняти час ⏳")

    file_path = f"downloads/{message.chat.id}_{int(time.time())}.mp4"

    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': file_path,
        'max_filesize': 50 * 1024 * 1024
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            bot.edit_message_text("Качаю відео на сервер...", message.chat.id, msg.message_id)
            ydl.download([url])

        bot.edit_message_text("Завантаження готове! Відправляю тобі... 🚀", message.chat.id, msg.message_id)

        with open(file_path, 'rb') as video:
            bot.send_video(message.chat.id, video)

        os.remove(file_path)
        bot.delete_message(message.chat.id, msg.message_id)

    except Exception as e:
        bot.send_message(message.chat.id,
                         f"Не можу завантажити. Можливо, файл порахував ще твою вагу (>50MB) або посилання криве як і ти.")
        print(f"Error: {e}")
        if os.path.exists(file_path):
            os.remove(file_path)


bot.polling(none_stop=True)