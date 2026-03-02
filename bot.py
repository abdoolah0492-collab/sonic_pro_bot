import telebot
from telebot import types
from PIL import Image, ImageDraw
import datetime
import random
import io
from tinydb import TinyDB, Query

# --- [ تنظیمات رئیس ] ---
TOKEN = "8207194571:AAHD2hT2JgHSz4K4w9b4dG3e5uZPsE02hHU"
ADMIN_ID = 6576023946 
CHANNEL_ID = "@your_channel" # در پی‌وی به ربات بفرستید تا ست شود

bot = telebot.TeleBot(TOKEN)
db = TinyDB('database.json') # دیتابیس واقعی
Group = Query()

# --- [ توابع سیستمی ] ---
def get_group(chat_id):
    res = db.search(Group.id == chat_id)
    if res: return res['data']
    default = {"active": False, "link": True, "welcome": True, "porn": True}
    db.insert({'id': chat_id, 'data': default})
    return default

def update_db(chat_id, key, value):
    data = get_group(chat_id)
    data[key] = value
    db.update({'data': data}, Group.id == chat_id)

def is_member(user_id):
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except: return True

# --- [ ۱. خوش‌آمدگویی گرافیکی واقعی ] ---
def make_welcome(name):
    img = Image.new('RGB', (800, 400), color=(20, 20, 20))
    d = ImageDraw.Draw(img)
    d.rectangle(, outline=(0, 255, 150), width=10)
    d.text((250, 160), f"WELCOME\n{name}", fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()

@bot.message_handler(content_types=['new_chat_members'])
def on_join(m):
    data = get_group(m.chat.id)
    if data["active"] and data["welcome"]:
        for u in m.new_chat_members:
            bot.send_photo(m.chat.id, make_welcome(u.first_name), 
            caption=f"✨ خوش آمدی <b>{u.first_name}</b>\n🟢 وضعیت ربات: فعال", parse_mode="HTML")

# --- [ ۲. قفل اجباری شیشه‌ای هوشمند ] ---
@bot.callback_query_handler(func=lambda c: c.data == "verify")
def on_verify(c):
    if is_member(c.from_user.id):
        bot.delete_message(c.message.chat.id, c.message.message_id)
        bot.send_message(c.message.chat.id, "<b>تایید شد ✅</b>\nحالا می‌توانید از ربات استفاده کنید.", parse_mode="HTML")
    else:
        bot.answer_callback_query(c.id, "❌ ابتدا عضو کانال شوید!", show_alert=True)

# --- [ ۳. دستورات مدیریتی واقعی ] ---
@bot.message_handler(func=lambda m: True)
def main(m):
    global CHANNEL_ID
    uid, cid, text = m.from_user.id, m.chat.id, m.text
    if not text: return

    # تنظیمات رئیس کل
    if uid == ADMIN_ID and text.startswith("@"):
        CHANNEL_ID = text
        bot.reply_to(m, f"✅ کانال قفل اجباری به <b>{text}</b> تغییر یافت.", parse_mode="HTML")
        return

    # قفل اجباری (مانع اصلی)
    if uid != ADMIN_ID and not is_member(uid):
        markup = types.InlineKeyboardMarkup().row(
            types.InlineKeyboardButton("📢 ورود مستقیم", url=f"tg://resolve?domain={CHANNEL_ID[1:]}"),
            types.InlineKeyboardButton("عضو شدم ✅", callback_data="verify")
        )
        bot.send_message(cid, "<b>⚠️ دسترسی محدود</b>\nبرای استفاده از ربات باید عضو کانال شوید 👇", reply_markup=markup, parse_mode="HTML")
        return

    data = get_group(cid)
    u_stat = bot.get_chat_member(cid, uid).status
    is_admin = u_stat in ['administrator', 'creator'] or uid == ADMIN_ID

    # مدیریت فعال‌سازی
    if is_admin:
        if text == "فعال": update_db(cid, "active", True); bot.reply_to(m, "<b>بیدار شدم 🟢</b>", parse_mode="HTML"); return
        if text == "غیرفعال": update_db(cid, "active", False); bot.reply_to(m, "<b>خوابیدم 🔴</b>", parse_mode="HTML"); return

    if not data["active"] and m.chat.type != "private": return

    # دستورات اجرایی واقعی
    if is_admin:
        if text.startswith("حذف "):
            try:
                n = int(text.split())
                for i in range(min(n, 100) + 1):
                    try: bot.delete_message(cid, m.message_id - i)
                    except: continue
                bot.send_message(cid, f"<b>پاکسازی {n} پیام انجام شد 🟢</b>", parse_mode="HTML")
            except: pass
        elif text == "بن" and m.reply_to_message:
            bot.ban_chat_member(cid, m.reply_to_message.from_user.id)
            bot.reply_to(m, "<b>اخراج شد 🔴</b>", parse_mode="HTML")
        elif text == "ارتقا" and m.reply_to_message:
            bot.promote_chat_member(cid, m.reply_to_message.from_user.id, can_delete_messages=True, can_invite_users=True)
            bot.reply_to(m, "<b>مدیر شد 🟢</b>", parse_mode="HTML")
        elif text == "بستن گروه":
            bot.set_chat_permissions(cid, types.ChatPermissions(can_send_messages=False))
            bot.reply_to(m, "<b>گروه قفل شد 🔴</b>", parse_mode="HTML")
        elif text == "بازکردن گروه":
            bot.set_chat_permissions(cid, types.ChatPermissions(can_send_messages=True))
            bot.reply_to(m, "<b>گروه باز شد 🟢</b>", parse_mode="HTML")

    # آنتی‌لینک واقعی
    if data["link"] and ("t.me" in text or "http" in text) and not is_admin:
        try: bot.delete_message(cid, m.message_id)
        except: pass

    # راهنما
    if text == "راهنما":
        bot.reply_to(m, "🚀 <b>پنل امپراتور سونیک</b>\n\n🔹 حذف [تعداد]\n🔹 بن / ارتقا\n🔹 بستن / بازکردن گروه\n🔹 فعال / غیرفعال", parse_mode="HTML")

bot.infinity_polling()
