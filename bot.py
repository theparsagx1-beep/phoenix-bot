import telebot
from telebot import types
import time
import json
import os

TOKEN = "8751698411:AAH4SbTII1hhkjJGM1iWQWPPzCgpYlAky5E"
bot = telebot.TeleBot(TOKEN)

# ================= فایل‌های ذخیره‌سازی =================
WARN_FILE = "warns.json"
DATA_FILE = "user_data.json"
FILTER_FILE = "filter.json"

def load_warns():
    if os.path.exists(WARN_FILE):
        with open(WARN_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_warns(data):
    with open(WARN_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_filter():
    if os.path.exists(FILTER_FILE):
        with open(FILTER_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"words": []}

def save_filter(data):
    with open(FILTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(user_id):
    data = load_data()
    uid = str(user_id)
    if uid not in data:
        data[uid] = {"messages": 0, "name": ""}
        save_data(data)
    return data[uid]

def save_user(user_id, user_data):
    data = load_data()
    data[str(user_id)] = user_data
    save_data(data)

def get_level(messages):
    return messages // 10 + 1

def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ['creator', 'administrator']
    except:
        return False

# ================= لاگ مدیریتی =================
def log_action(chat_id, action, admin_name, target_name, reason=""):
    text = f"""
📝 **لاگ مدیریتی**

👮‍♂️ ادمین: {admin_name}
👤 کاربر: {target_name}
⚡ اقدام: {action}
{f"📋 دلیل: {reason}" if reason else ""}
⏰ زمان: {time.strftime('%Y-%m-%d %H:%M:%S')}
"""
    try:
        bot.send_message(chat_id, text)
    except:
        pass

# ================= استارت =================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "💐 سلام! ربات مدیریتی روشن شد ✅\n📚 برای دیدن دستورات، «راهنما» رو بفرست.")

# ================= راهنما =================
@bot.message_handler(func=lambda m: m.text in ["راهنما", "help", "/help", "📚 راهنما"])
def help_cmd(message):
    text = """
📚 **راهنمای کامل ربات مدیریتی** ✨

👮‍♂️ **مدیریتی:**
🚫 بن - اخراج کاربر (با ریپلای)
✅ آنبن - لغو اخراج (با ریپلای)
🔇 سکوت 5 - سکوت ۵ دقیقه (با ریپلای)
🔊 حذف سکوت - آزاد کردن (با ریپلای)
🗑 حذف - پاک کردن پیام (با ریپلای)
🧹 پاکسازی - حذف چند پیام (با ریپلای)
📌 سنجاق - پین کردن پیام (با ریپلای)

⚠️ **اخطار:**
⚠️ اخطار - اخطار دادن (با ریپلای)
✅ حذف اخطار - پاک کردن اخطارها

🔒 **گروهی:**
🔒 قفل - قفل گروه
🔓 باز کردن - باز کردن گروه
📜 تنظیم قوانین - ثبت قانون
📖 قوانین - نمایش قوانین
🔗 لینک - لینک گروه
👥 ادمین‌ها - لیست ادمین‌ها

🚫 **فیلتر:**
➕ فیلتر کلمه - افزودن کلمه ممنوع
➖ حذف فیلتر - حذف کلمه
📋 لیست فیلتر - نمایش کلمات

🔒 **قفل انواع پیام:**
قفل استیکر - قفل استیکر
قفل گیف - قفل گیف
قفل عکس - قفل عکس
قفل ویدیو - قفل ویدیو
قفل فوروارد - قفل فوروارد

📊 **نظرسنجی:**
نظرسنجی سوال؟ - ساخت نظرسنجی

📊 **آمار و سطح:**
📊 آمار - آمار گروه
⭐ سطح - نمایش سطح کاربر

🎯 **کاربری:**
🆔 ایدی - آیدی عددی شما
📚 راهنما - این راهنما
"""
    bot.reply_to(message, text)

# ================= سنجاق پیام =================
@bot.message_handler(func=lambda m: m.text in ["سنجاق", "پین", "/pin"])
def pin_message(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن پین کنن!")
        return
    if message.reply_to_message:
        try:
            bot.pin_chat_message(message.chat.id, message.reply_to_message.message_id)
            bot.reply_to(message, "📌 پیام سنجاق شد!")
        except:
            bot.reply_to(message, "❌ من دسترسی پین کردن ندارم!")
    else:
        bot.reply_to(message, "⚠️ روی پیام ریپلای بزن و بنویس: سنجاق")

# ================= فیلتر کلمات =================
@bot.message_handler(func=lambda m: m.text.startswith("فیلتر کلمه"))
def add_filter(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    
    word = message.text.replace("فیلتر کلمه", "").strip()
    if not word:
        bot.reply_to(message, "⚠️ بنویس: فیلتر کلمه [کلمه]")
        return
    
    filter_data = load_filter()
    if word not in filter_data["words"]:
        filter_data["words"].append(word)
        save_filter(filter_data)
        bot.reply_to(message, f"✅ کلمه «{word}» به فیلتر اضافه شد!")
    else:
        bot.reply_to(message, "⚠️ این کلمه قبلاً اضافه شده!")

@bot.message_handler(func=lambda m: m.text.startswith("حذف فیلتر"))
def remove_filter(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    
    word = message.text.replace("حذف فیلتر", "").strip()
    filter_data = load_filter()
    
    if word in filter_data["words"]:
        filter_data["words"].remove(word)
        save_filter(filter_data)
        bot.reply_to(message, f"✅ کلمه «{word}» از فیلتر حذف شد!")
    else:
        bot.reply_to(message, "❌ این کلمه توی فیلتر نیست!")

@bot.message_handler(func=lambda m: m.text in ["لیست فیلتر", "فیلترها"])
def list_filter(message):
    filter_data = load_filter()
    if filter_data["words"]:
        text = "🚫 **کلمات فیلتر شده:**\n"
        for word in filter_data["words"]:
            text += f"• {word}\n"
        bot.reply_to(message, text)
    else:
        bot.reply_to(message, "📋 هیچ کلمه‌ای فیلتر نشده!")

# ================= قفل انواع پیام =================
locked_types = {
    "sticker": False,
    "gif": False,
    "photo": False,
    "video": False,
    "forward": False
}

@bot.message_handler(func=lambda m: m.text in ["قفل استیکر"])
def lock_sticker(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["sticker"] = True
    bot.reply_to(message, "🔒 استیکر قفل شد!")

@bot.message_handler(func=lambda m: m.text in ["قفل گیف"])
def lock_gif(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["gif"] = True
    bot.reply_to(message, "🔒 گیف قفل شد!")

@bot.message_handler(func=lambda m: m.text in ["قفل عکس"])
def lock_photo(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["photo"] = True
    bot.reply_to(message, "🔒 عکس قفل شد!")

@bot.message_handler(func=lambda m: m.text in ["قفل ویدیو"])
def lock_video(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["video"] = True
    bot.reply_to(message, "🔒 ویدیو قفل شد!")

@bot.message_handler(func=lambda m: m.text in ["قفل فوروارد"])
def lock_forward(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["forward"] = True
    bot.reply_to(message, "🔒 فوروارد قفل شد!")

@bot.message_handler(func=lambda m: m.text in ["باز کردن همه", "آزاد کردن همه"])
def unlock_all(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    locked_types["sticker"] = False
    locked_types["gif"] = False
    locked_types["photo"] = False
    locked_types["video"] = False
    locked_types["forward"] = False
    bot.reply_to(message, "🔓 همه چیز آزاد شد!")

# ================= نظرسنجی =================
@bot.message_handler(func=lambda m: m.text.startswith("نظرسنجی"))
def create_poll(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها!")
        return
    
    question = message.text.replace("نظرسنجی", "").strip()
    if not question:
        bot.reply_to(message, "⚠️ بنویس: نظرسنجی سوال؟")
        return
    
    bot.send_poll(
        message.chat.id,
        question=question,
        options=["👍 بله", "👎 نه"]
    )

# ================= پیام خوش آمد =================
@bot.message_handler(content_types=['new_chat_members'])
def welcome(message):
    for user in message.new_chat_members:
        name = user.first_name or "کاربر"
        bot.send_message(message.chat.id, f"👋 خوش اومدی {name} عزیز! 🌹")

# ================= پیام خداحافظی =================
@bot.message_handler(content_types=['left_chat_member'])
def goodbye(message):
    name = message.left_chat_member.first_name or "کاربر"
    bot.send_message(message.chat.id, f"😢 {name} از گروه رفت!")

# ================= اخراج =================
@bot.message_handler(func=lambda m: m.text in ["بن", "اخراج", "/ban"])
def ban_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن بن کنن!")
        return
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        target_name = message.reply_to_message.from_user.first_name or "کاربر"
        admin_name = message.from_user.first_name or "کاربر"
        try:
            bot.ban_chat_member(message.chat.id, user_id)
            bot.reply_to(message, "⛔ کاربر بن شد!")
            log_action(message.chat.id, "بن", admin_name, target_name)
        except:
            bot.reply_to(message, "❌ من دسترسی بن کردن ندارم!")
    else:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و دستور رو بفرست")

# ================= لغو اخراج =================
@bot.message_handler(func=lambda m: m.text in ["آنبن", "لغو اخراج", "/unban"])
def unban_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن آنبن کنن!")
        return
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        try:
            bot.unban_chat_member(message.chat.id, user_id)
            bot.reply_to(message, "✅ کاربر آنبن شد!")
        except:
            bot.reply_to(message, "❌ من دسترسی آنبن کردن ندارم!")
    else:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و دستور رو بفرست")

# ================= سکوت =================
@bot.message_handler(func=lambda m: m.text.startswith("سکوت"))
def mute_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن سکوت کنن!")
        return
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و بنویس: سکوت 5")
        return
    
    user_id = message.reply_to_message.from_user.id
    seconds = 5 * 60
    time_text = "۵ دقیقه"
    
    text = message.text.replace("سکوت", "").strip()
    
    if text:
        if "روز" in text:
            days = int(text.replace("روز", "").strip())
            seconds = days * 86400
            time_text = f"{days} روز"
        elif "ساعت" in text:
            hours = int(text.replace("ساعت", "").strip())
            seconds = hours * 3600
            time_text = f"{hours} ساعت"
        elif text.isdigit():
            minutes = int(text)
            seconds = minutes * 60
            time_text = f"{minutes} دقیقه"
    
    try:
        until_date = int(time.time()) + seconds
        bot.restrict_chat_member(
            message.chat.id, 
            user_id, 
            can_send_messages=False,
            until_date=until_date
        )
        bot.reply_to(message, f"🔇 کاربر برای {time_text} سکوت شد!")
        target_name = message.reply_to_message.from_user.first_name or "کاربر"
        admin_name = message.from_user.first_name or "کاربر"
        log_action(message.chat.id, f"سکوت {time_text}", admin_name, target_name)
    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {e}")

# ================= حذف سکوت =================
@bot.message_handler(func=lambda m: m.text in ["حذف سکوت", "آزاد کردن", "/unmute"])
def unmute_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن سکوت رو حذف کنن!")
        return
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        try:
            bot.restrict_chat_member(
                message.chat.id, 
                user_id, 
                can_send_messages=True,
                until_date=0
            )
            bot.reply_to(message, "🔊 سکوت کاربر برداشته شد!")
        except:
            bot.reply_to(message, "❌ من دسترسی لازم رو ندارم!")
    else:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و دستور رو بفرست")

# ================= حذف پیام =================
@bot.message_handler(func=lambda m: m.text in ["حذف", "پاک", "/del"])
def del_msg(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن پیام حذف کنن!")
        return
    if message.reply_to_message:
        try:
            bot.delete_message(message.chat.id, message.reply_to_message.message_id)
            bot.delete_message(message.chat.id, message.message_id)
        except:
            bot.reply_to(message, "❌ من دسترسی حذف پیام ندارم!")
    else:
        bot.reply_to(message, "⚠️ روی پیام ریپلای بزن و دستور رو بفرست")

# ================= پاکسازی =================
@bot.message_handler(func=lambda m: m.text in ["پاکسازی", "پاک کردن", "/purge"])
def purge_msgs(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن پاکسازی کنن!")
        return
    if message.reply_to_message:
        try:
            msg_id = message.reply_to_message.message_id
            current_id = message.message_id
            deleted = 0
            for i in range(msg_id, current_id + 1):
                try:
                    bot.delete_message(message.chat.id, i)
                    deleted += 1
                except:
                    pass
            bot.send_message(message.chat.id, f"🧹 {deleted} پیام پاک شد!")
        except:
            bot.reply_to(message, "❌ خطا در پاکسازی پیام‌ها")
    else:
        bot.reply_to(message, "⚠️ روی پیام ریپلای بزن و دستور رو بفرست")

# ================= قفل گروه =================
@bot.message_handler(func=lambda m: m.text in ["قفل", "بستن", "/lock", "🔒 قفل"])
def lock_chat(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن گروه رو قفل کنن!")
        return
    try:
        bot.set_chat_permissions(
            message.chat.id, 
            telebot.types.ChatPermissions(can_send_messages=False)
        )
        bot.reply_to(message, "🔒 گروه قفل شد!")
    except:
        bot.reply_to(message, "❌ من دسترسی قفل کردن ندارم!")

# ================= باز کردن گروه =================
@bot.message_handler(func=lambda m: m.text in ["باز کردن", "آزاد", "/unlock", "🔓 باز کردن"])
def unlock_chat(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن گروه رو باز کنن!")
        return
    try:
        bot.set_chat_permissions(
            message.chat.id, 
            telebot.types.ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_send_stickers=True,
                can_send_gifs=True,
                can_send_photos=True,
                can_send_videos=True
            )
        )
        bot.reply_to(message, "🔓 گروه باز شد!")
    except:
        bot.reply_to(message, "❌ من دسترسی باز کردن ندارم!")

# ================= قوانین =================
rules_text = "هنوز قانونی تنظیم نشده!"

@bot.message_handler(func=lambda m: m.text.startswith("تنظیم قوانین"))
def set_rules(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن قوانین رو تنظیم کنن!")
        return
    
    global rules_text
    if message.reply_to_message:
        rules_text = message.reply_to_message.text
    else:
        rules_text = message.text.replace("تنظیم قوانین", "").strip()
    bot.reply_to(message, "📜 قوانین ثبت شد!")

@bot.message_handler(func=lambda m: m.text in ["قوانین", "قانون", "/rules", "📖 قوانین"])
def show_rules(message):
    bot.reply_to(message, f"📖 **قوانین گروه:**\n{rules_text}")

# ================= لینک گروه =================
@bot.message_handler(func=lambda m: m.text in ["لینک", "دعوت", "/link", "🔗 لینک"])
def chat_link(message):
    try:
        link = bot.export_chat_invite_link(message.chat.id)
        bot.reply_to(message, f"🔗 لینک گروه:\n{link}")
    except:
        bot.reply_to(message, "❌ من دسترسی ساخت لینک ندارم!")

# ================= لیست ادمین‌ها =================
@bot.message_handler(func=lambda m: m.text in ["ادمین‌ها", "مدیران", "/admins", "👥 ادمین‌ها"])
def list_admins(message):
    try:
        admins = bot.get_chat_administrators(message.chat.id)
        text = "👥 **لیست ادمین‌ها:**\n"
        for admin in admins:
            name = admin.user.first_name or "کاربر"
            text += f"• {name}\n"
        bot.reply_to(message, text)
    except:
        bot.reply_to(message, "❌ خطا در دریافت لیست ادمین‌ها")

# ================= آیدی کاربر =================
@bot.message_handler(func=lambda m: m.text in ["ایدی", "آیدی", "/id", "🆔 ایدی"])
def user_id(message):
    bot.reply_to(message, f"🆔 آیدی شما: {message.from_user.id}")

# ================= سیستم اخطار =================
@bot.message_handler(func=lambda m: m.text in ["اخطار", "هشدار", "/warn"])
def warn_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن اخطار بدن!")
        return
    
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و بنویس: اخطار")
        return
    
    user_id = message.reply_to_message.from_user.id
    warns = load_warns()
    uid = str(user_id)
    
    if uid not in warns:
        warns[uid] = {"count": 0, "name": message.reply_to_message.from_user.first_name or "کاربر"}
    
    warns[uid]["count"] += 1
    warns[uid]["name"] = message.reply_to_message.from_user.first_name or "کاربر"
    save_warns(warns)
    
    warn_count = warns[uid]["count"]
    name = warns[uid]["name"]
    
    if warn_count >= 5:
        try:
            bot.ban_chat_member(message.chat.id, user_id)
            warns[uid]["count"] = 0
            save_warns(warns)
            bot.reply_to(message, f"🚫 {name} به دلیل ۵ اخطار بن شد!")
            admin_name = message.from_user.first_name or "کاربر"
            log_action(message.chat.id, "بن خودکار (۵ اخطار)", admin_name, name)
        except:
            bot.reply_to(message, f"⚠️ {name} {warn_count}/5 اخطار گرفت!")
    else:
        bot.reply_to(message, f"⚠️ {name} اخطار گرفت! ({warn_count}/5)")
        admin_name = message.from_user.first_name or "کاربر"
        log_action(message.chat.id, "اخطار", admin_name, name)

@bot.message_handler(func=lambda m: m.text in ["حذف اخطار", "پاک کردن اخطار", "/unwarn"])
def unwarn_user(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(message, "⛔ فقط ادمین‌ها می‌تونن اخطار حذف کنن!")
        return
    
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ روی پیام کاربر ریپلای بزن و بنویس: حذف اخطار")
        return
    
    user_id = message.reply_to_message.from_user.id
    warns = load_warns()
    uid = str(user_id)
    
    if uid in warns:
        warns[uid]["count"] = 0
        save_warns(warns)
        bot.reply_to(message, "✅ اخط
