import os
import asyncio
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
STRING_SESSION = os.getenv("STRING_SESSION")  # اگر هست ازش استفاده می‌کنیم
SESSION_NAME = os.getenv("SESSION_NAME", "selfbot")
AUTO_REPLY_TEXT = os.getenv("AUTO_REPLY_TEXT", "سلام — الان در دسترس نیستم.")
FORWARD_FROM = os.getenv("FORWARD_FROM")  # e.g. @NewsByWaxan
FORWARD_TO = os.getenv("FORWARD_TO", "me")  # "me" یا chat id یا @username
WELCOME_TEXT = os.getenv("WELCOME_TEXT", "خوش اومدی 🌹")
HOT_RELOAD = os.getenv("HOT_RELOAD", "1") == "1"  # اگر 1 باشه سِت می‌کنیم

# client creation (use string session if provided)
if STRING_SESSION and STRING_SESSION.strip():
    client = TelegramClient(StringSession(STRING_SESSION), SESSION_NAME, API_HASH)
else:
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

auto_reply_enabled = True

# Anti-AFK: هر 30 ثانیه read ack به خود می‌فرسته
async def anti_afk():
    await client.wait_until_connected()
    while True:
        try:
            await client.send_read_acknowledge('me')
        except Exception:
            pass
        await asyncio.sleep(30)

# پاسخ خودکار در پی‌وی
@client.on(events.NewMessage(incoming=True))
async def auto_reply(event):
    try:
        if event.is_private and auto_reply_enabled and not event.out:
            await event.reply(AUTO_REPLY_TEXT)
    except Exception as e:
        print("auto_reply error:", e)

# دستورات مدیریتی از طرف خودِ صاحب (from_users='me')
@client.on(events.NewMessage(from_users='me', pattern=r'^\.on$'))
async def enable_auto(event):
    global auto_reply_enabled
    auto_reply_enabled = True
    await event.reply("✅ پاسخ خودکار روشن شد")

@client.on(events.NewMessage(from_users='me', pattern=r'^\.off$'))
async def disable_auto(event):
    global auto_reply_enabled
    auto_reply_enabled = False
    await event.reply("🚫 پاسخ خودکار خاموش شد")

@client.on(events.NewMessage(from_users='me', pattern=r'^\.ping$'))
async def ping(event):
    await event.reply("✅ آنلاینم")

@client.on(events.NewMessage(from_users='me', pattern=r'^\.id$'))
async def get_id(event):
    await event.reply(f"Chat ID:\n`{event.chat_id}`")

# خوشامدگویی در گروه‌ها
@client.on(events.ChatAction)
async def welcome(event):
    try:
        if event.user_joined or event.user_added:
            # send welcome in the group where join happened
            await event.reply(WELCOME_TEXT)
    except Exception as e:
        print("welcome error:", e)

# فوروارد از کانال مشخص به مقصد
if FORWARD_FROM:
    @client.on(events.NewMessage(chats=FORWARD_FROM))
    async def forwarder(event):
        try:
            await event.forward_to(FORWARD_TO)
        except Exception as e:
            print("forward error:", e)

# Optional: hot reload (reload env variables on SIGHUP)
def reload_env():
    from importlib import reload
    load_dotenv(override=True)
    print("ENV reloaded.")

async def main():
    await client.start()
    print("✅ Userbot started")
    asyncio.create_task(anti_afk())
    # run forever
    await client.run_until_disconnected()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped by user")
