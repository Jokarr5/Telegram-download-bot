import os
import telebot
import yt_dlp
from flask import Flask
from threading import Thread

البيانات الخاصة بك
BOT_TOKEN = "8688733719:AAE21eBSlmIQe_MJAl7d1CGJu3mbqivbrVo"
CHANNEL_ID = "@Down3_2bot" # تأكد من رفع البوت مشرفاً في هذه القناة

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask('')

سيرفر وهمي لإبقاء منصة Render سعيدة ولضمان عدم توقف البوت
@app.route('/')
def home():
return "Bot is running perfectly!"

def run_flask():
# Render يعطي منفذ تلقائي عبر متغير البيئة PORT
port = int(os.environ.get("PORT", 8080))
app.run(host='0.0.0.0', port=port)

دالة للتحقق من الاشتراك الإجباري
def check_sub(user_id):
try:
member = bot.get_chat_member(CHANNEL_ID, user_id)
if member.status in ['creator', 'administrator', 'member']:
return True
return False
except Exception as e:
print(f"Error checking sub: {e}")
return True

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
user_id = message.from_user.id
if not check_sub(user_id):
bot.reply_to(message, f"❌ عذراً! يجب عليك الاشتراك في قناتنا أولاً لاستخدام البوت:\n{CHANNEL_ID}\n\nبعد الاشتراك، أرسل /start مجدداً.")
return
bot.reply_to(message, "أهلاً بك! أرسل لي أي رابط فيديو (يوتيوب، تيك توك، فيسبوك...) وسأقوم بتحميله وإرساله لك فوراً. 🚀")

@bot.message_handler(func=lambda message: True)
def handle_links(message):
user_id = message.from_user.id
url = message.text

if not check_sub(user_id):
bot.reply_to(message, f"❌ عذراً! تم إيقاف الخدمة. يرجى الاشتراك في القناة أولاً لتفعيل البوت:\n{CHANNEL_ID}")
return

if not url.startswith("http"):
bot.reply_to(message, "الرجاء إرسال رابط صحيح يبدأ بـ http أو https.")
return

msg = bot.reply_to(message, "⏳ جاري معالجة الرابط وتحميل الفيديو، يرجى الانتظار...")

ydl_opts = {
'outtmpl': f'downloads/{user_id}_%(title)s.%(ext)s',
'format': 'best[ext=mp4]/best',
'max_filesize': 45 * 1024 * 1024,
}

try:
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
info = ydl.extract_info(url, download=True)
filename = ydl.prepare_filename(info)

bot.edit_message_text("🔄 جاري رفع الفيديو إلى تلغرام...", chat_id=message.chat.id, message_id=msg.message_id)
with open(filename, 'rb') as video:
bot.send_video(message.chat.id, video, caption="تم التحميل بنجاح عبر البوت الخاص بنا! ✨")

os.remove(filename)
bot.delete_message(chat_id=message.chat.id, message_id=msg.message_id)

except Exception as e:
bot.edit_message_text(f"❌ حدث خطأ أثناء التحميل. تأكد من أن الرابط مدعوم أو أن حجم الفيديو ليس كبيراً جداً.", chat_id=message.chat.id, message_id=msg.message_id)
print(f"Error: {e}")

تشغيل السيرفر الويب والبوت معاً في نفس الوقت
if name == 'main':
if not os.path.exists('downloads'):
os.makedirs('downloads')

# تشغيل سيرفر Flask في مسار منفصل (Thread)
t = Thread(target=run_flask)
t.start()

print("البوت يعمل الآن...")
bot.infinity_polling()