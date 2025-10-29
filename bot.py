# bot.py
import asyncio
import datetime
import os
import pytz
from telegram import ChatPermissions
from telegram.ext import ApplicationBuilder

# ====== إعدادات البوت ======
# ضع توكن البوت هنا أو استخدم متغير بيئي TG_BOT_TOKEN
TOKEN = os.environ.get("TG_BOT_TOKEN") or "8294186242:AAFwulnY6rypIjVHhx95Jw7zaQc8hAS4-Sg"

# ====== إعدادات القروب ======
GROUP_ID = int(os.environ.get("TG_GROUP_ID") or -1003172999691)
MAKKAH_TZ = pytz.timezone("Asia/Riyadh")

# ====== رسائل فتح وإغلاق القروب ======
OPEN_MSG = (
    "السلام عليكم ورحمة الله وبركاته أخواننا الكرام،\n"
    "تم فتح القروب اليوم مع العلم أنه سيُغلق في تمام الساعة 5 مساءاً بتوقيت مكة المكرمة\n"
    "وشكرا."
)
CLOSE_MSG = (
    "إخواننا الكرام، تم إغلاق القروب اليوم.\n"
    "موعدنا غدا في تمام الساعة 8 صباحاً\n"
    "والسلام عليكم ورحمة الله وبركاته."
)

# ====== دالة فتح القروب ======
async def open_group(app):
    perms = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )
    try:
        await app.bot.set_chat_permissions(GROUP_ID, perms)
        await app.bot.send_message(GROUP_ID, OPEN_MSG)
        print(f"[{datetime.datetime.now()}] Group opened")
    except Exception as e:
        print("Error in open_group:", e)

# ====== دالة قفل القروب ======
async def close_group(app):
    perms = ChatPermissions(
        can_send_messages=False,
        can_send_media_messages=False,
        can_send_polls=False,
        can_send_other_messages=False,
        can_add_web_page_previews=False,
    )
    try:
        await app.bot.set_chat_permissions(GROUP_ID, perms)
        await app.bot.send_message(GROUP_ID, CLOSE_MSG)
        print(f"[{datetime.datetime.now()}] Group closed")
    except Exception as e:
        print("Error in close_group:", e)

# ====== دالة الجدولة ======
async def scheduler(app):
    while True:
        now = datetime.datetime.now(MAKKAH_TZ)
        today_open = now.replace(hour=8, minute=0, second=0, microsecond=0)
        today_close = now.replace(hour=17, minute=0, second=0, microsecond=0)

        if now < today_open:
            wait = (today_open - now).total_seconds()
            print("Waiting until open for", wait, "seconds")
            await asyncio.sleep(wait)
            await open_group(app)
        elif now < today_close:
            wait = (today_close - now).total_seconds()
            print("Waiting until close for", wait, "seconds")
            await asyncio.sleep(wait)
            await close_group(app)
        else:
            # بعد 5 مساءً -> انتظر حتى 8 صباحًا غدًا
            tomorrow = now + datetime.timedelta(days=1)
            next_open = tomorrow.replace(hour=8, minute=0, second=0, microsecond=0)
            wait = (next_open - now).total_seconds()
            print("Waiting until tomorrow open for", wait, "seconds")
            await asyncio.sleep(wait)
            await open_group(app)

# ====== الدالة الرئيسية ======
async def main():
    if TOKEN is None or TOKEN == "" or TOKEN == "PUT_YOUR_TOKEN_HERE":
        print("ERROR: Please set your bot token in TOKEN variable or as TG_BOT_TOKEN env variable.")
        return

    app = ApplicationBuilder().token(TOKEN).build()
    # تشغيل الجدولة في الخلفية
    asyncio.create_task(scheduler(app))
    print("Bot started. Scheduler is running...")
    # تشغيل البوت بشكل آمن
    await app.run_polling()

# ====== تشغيل البوت ======
if __name__ == "__main__":
    import nest_asyncio
    nest_asyncio.apply()  # لتجنب مشاكل event loop
    import asyncio
    asyncio.run(main())
