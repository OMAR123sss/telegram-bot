main_code = '''import telebot
from telebot import types
import time
import os

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

bot = telebot.TeleBot(TOKEN)

user_state = {}
approved_users = set()
pending_users = set()
blacklisted_users = set()
admin_id = 2117383451
whitelisted_users = {2117383451, 5790300029}

def xor_encrypt_decrypt(text, key=123):
    return ''.join(chr(ord(char) ^ key) for char in text)

@bot.message_handler(commands=['start'])
def start(message):
    try:
        if message.chat.id in blacklisted_users:
            bot.send_message(message.chat.id, "أنت محظور من قبل المطور @R_A_52.")
            return
        if message.chat.id in whitelisted_users:
            approved_users.add(message.chat.id)
            show_main_menu(message)
        elif message.chat.id in approved_users:
            show_main_menu(message)
        elif message.chat.id in pending_users:
            bot.send_message(message.chat.id, "انتظر حتى يتم الموافقة عليك من قبل الادمن.")
        else:
            pending_users.add(message.chat.id)
            send_approval_request(message)
            welcome_image_url = "https://i.imgur.com/eGLIoy6.jpg"
            bot.send_photo(message.chat.id, welcome_image_url, caption="اهلا بك في بوت التشفير 2.0.4:")
    except Exception as e:
        print(f"Error in start: {e}")

def send_approval_request(message):
    try:
        if message.chat.id not in pending_users:
            return
        user_info = f"مستخدم جديد يحتاج للموافقة:\\nID: {message.chat.id}\\nUsername: {message.from_user.username}"
        markup = types.InlineKeyboardMarkup()
        approve_button = types.InlineKeyboardButton("✅ موافقة", callback_data=f'approve_{message.chat.id}')
        markup.add(approve_button)
        bot.send_message(admin_id, user_info, reply_markup=markup)
    except Exception as e:
        print(f"Error in send_approval_request: {e}")

def show_main_menu(message):
    try:
        markup = types.InlineKeyboardMarkup()
        encrypt_button = types.InlineKeyboardButton("🔒 تشفير", callback_data='encrypt')
        decrypt_button = types.InlineKeyboardButton("🔓 فك تشفير", callback_data='decrypt')
        markup.add(encrypt_button, decrypt_button)
        bot.send_message(message.chat.id, "اختر خيارًا:", reply_markup=markup)
    except Exception as e:
        print(f"Error in show_main_menu: {e}")

def show_admin_menu(message):
    try:
        if message.chat.id == admin_id:
            markup = types.InlineKeyboardMarkup()
            blacklist_button = types.InlineKeyboardButton("🚫 حظر", callback_data='blacklist')
            unblacklist_button = types.InlineKeyboardButton("✅ رفع الحظر", callback_data='unblacklist')
            markup.add(blacklist_button, unblacklist_button)
            bot.send_message(message.chat.id, "مرحبا بك ايه المطور", reply_markup=markup)
        else:
            bot.send_message(message.chat.id, "أنت لست المطور.")
    except Exception as e:
        print(f"Error in show_admin_menu: {e}")

def show_developer_menu(message):
    try:
        if message.chat.id == admin_id:
            markup = types.InlineKeyboardMarkup()
            admin_menu_button = types.InlineKeyboardButton("قائمة المطورين", callback_data='admin_menu')
            markup.add(admin_menu_button)
            bot.send_message(message.chat.id, "مرحبا بك في قائمة المطورين!", reply_markup=markup)
        else:
            bot.send_message(message.chat.id, "أنت لست المطور.")
    except Exception as e:
        print(f"Error in show_developer_menu: {e}")

@bot.message_handler(commands=['developer'])
def handle_developer_command(message):
    show_developer_menu(message)

@bot.callback_query_handler(func=lambda call: call.data.startswith('approve_'))
def approve_user(call):
    try:
        user_id = int(call.data.split('_')[1])
        if user_id in pending_users:
            pending_users.remove(user_id)
            approved_users.add(user_id)
            bot.send_message(user_id, "تمت الموافقة عليك! يمكنك الآن استخدام البوت.")
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="تمت الموافقة على المستخدم.")
        else:
            bot.send_message(call.message.chat.id, "هذا المستخدم ليس في قائمة الانتظار.")
    except Exception as e:
        print(f"Error in approve_user: {e}")

@bot.callback_query_handler(func=lambda call: call.data == 'blacklist')
def blacklist_user(call):
    try:
        bot.send_message(call.message.chat.id, "أرسل ID الشخص الذي تريد حظره:")
        user_state[call.message.chat.id] = 'blacklist'
    except Exception as e:
        print(f"Error in blacklist_user: {e}")

@bot.callback_query_handler(func=lambda call: call.data == 'unblacklist')
def unblacklist_user(call):
    try:
        bot.send_message(call.message.chat.id, "أرسل ID الشخص الذي تريد رفع الحظر عنه:")
        user_state[call.message.chat.id] = 'unblacklist'
    except Exception as e:
        print(f"Error in unblacklist_user: {e}")

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    try:
        if call.data == 'encrypt':
            user_state[call.message.chat.id] = 'encrypt'
            bot.send_message(call.message.chat