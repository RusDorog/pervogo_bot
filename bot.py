import telebot
from telebot import types
import time
import json
import os

TOKEN = "9155030297:AAGWX1QfAzjp4JdWm-m2qwAfYJZn2eIqsNk"
CHANNEL = "@pervogo_news"
ADMIN_ID = 1521804607  # ваш Telegram ID (число, без кавычек)
USERS_FILE = "users.json"

bot = telebot.TeleBot(TOKEN)

# ---------- База пользователей ----------
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def register_user(message):
    users = load_users()
    uid = str(message.from_user.id)
    if uid not in users:
        users[uid] = {
            "username": message.from_user.username or "",
            "first_name": message.from_user.first_name or "",
            "joined": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        save_users(users)
        print(f"[DB] Новый пользователь: {uid} @{message.from_user.username}")

# ---------- Антифлуд ----------
last_request = {}
def is_flood(user_id):
    now = time.time()
    if user_id in last_request and now - last_request[user_id] < 2:
        return True
    last_request[user_id] = now
    return False

# ---------- Проверка подписки ----------
def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception as e:
        print(f"[ОШИБКА] Проверка подписки: {e}")
        return False

# ---------- Меню ----------
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton("📊 Мой статус"),
        types.KeyboardButton("📢 Канал"),
        types.KeyboardButton("ℹ️ Помощь")
    )
    return markup

def send_subscribe_message(chat_id, text="Чтобы пользоваться ботом, подпишитесь на наш канал 👇"):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("📢 Перейти в канал", url=f"https://t.me/{CHANNEL.lstrip('@')}"),
        types.InlineKeyboardButton("✅ Я подписался", callback_data="check_sub")
    )
    bot.send_message(chat_id, text, reply_markup=markup)

# ---------- /start ----------
@bot.message_handler(commands=['start'])
def start(message):
    register_user(message)
    user_id = message.from_user.id
    name = message.from_user.first_name or "друг"
    print(f"[LOG] /start от @{message.from_user.username} (id={user_id})")

    if is_flood(user_id):
        bot.send_message(message.chat.id, "⏳ Не так быстро! Подождите пару секунд.")
        return

    if is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            f"Привет, {name}! 👋\n\n"
            f"Добро пожаловать в бот канала {CHANNEL}.\n"
            f"Вы подписаны — спасибо! 🙌\n\n"
            f"Пользуйтесь кнопками меню ниже 👇",
            reply_markup=main_menu()
        )
    else:
        send_subscribe_message(
            message.chat.id,
            f"Привет, {name}! 👋\n\n"
            f"Чтобы пользоваться ботом, подпишитесь на канал {CHANNEL}.\n"
            f"После подписки нажмите «✅ Я подписался»."
        )

# ---------- Проверка подписки ----------
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_sub(call):
    user_id = call.from_user.id
    print(f"[LOG] Проверка подписки от @{call.from_user.username}")
    if is_subscribed(user_id):
        bot.answer_callback_query(call.id, "Подписка подтверждена ✅")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"Спасибо за подписку, {call.from_user.first_name}! 🙌\n\n"
                 f"Теперь вам доступны кнопки меню ниже 👇"
        )
        bot.send_message(call.message.chat.id, "Главное меню:", reply_markup=main_menu())
    else:
        bot.answer_callback_query(call.id, "Вы ещё не подписались ❌", show_alert=True)

# ---------- Статус ----------
@bot.message_handler(commands=['status'])
def status_cmd(message):
    register_user(message)
    if is_subscribed(message.from_user.id):
        bot.send_message(message.chat.id, f"✅ Вы подписаны на {CHANNEL}. Спасибо!", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, f"❌ Вы не подписаны на {CHANNEL}.")
        send_subscribe_message(message.chat.id)

@bot.message_handler(func=lambda m: m.text == "📊 Мой статус")
def status_btn(message):
    status_cmd(message)

# ---------- Канал ----------
@bot.message_handler(commands=['channel'])
def channel_cmd(message):
    bot.send_message(
        message.chat.id,
        f"Наш канал: {CHANNEL}\nСсылка: https://t.me/{CHANNEL.lstrip('@')}",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == "📢 Канал")
def channel_btn(message):
    channel_cmd(message)

# ---------- Помощь ----------
@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.send_message(
        message.chat.id,
        "ℹ️ Доступные действия:\n\n"
        "📊 Мой статус — проверить подписку\n"
        "📢 Канал — ссылка на канал\n"
        "ℹ️ Помощь — это сообщение\n\n"
        f"Если бот не видит подписку — убедитесь, что вы подписаны на {CHANNEL}, "
        "и нажмите «Я подписался» ещё раз.",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == "ℹ️ Помощь")
def help_btn(message):
    help_cmd(message)

# ---------- Админ: /stats ----------
@bot.message_handler(commands=['stats'])
def stats_cmd(message):
    if message.from_user.id != ADMIN_ID:
        return
    users = load_users()
    bot.send_message(message.chat.id, f"👥 Пользователей в базе: {len(users)}")

# ---------- Админ: /broadcast ----------
@bot.message_handler(commands=['broadcast'])
def broadcast_cmd(message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Использование: /broadcast Текст сообщения")
        return
    text = parts[1]
    users = load_users()
    ok, fail = 0, 0
    for uid in users:
        try:
            bot.send_message(int(uid), text)
            ok += 1
            time.sleep(0.05)
        except Exception:
            fail += 1
    bot.send_message(message.chat.id, f"✅ Отправлено: {ok}\n❌ Ошибок: {fail}")

# ---------- Fallback ----------
@bot.message_handler(func=lambda m: True)
def fallback(message):
    register_user(message)
    print(f"[LOG] fallback: {message.text!r} от @{message.from_user.username}")
    bot.send_message(
        message.chat.id,
        "Я вас не понял 🤔\nВоспользуйтесь кнопками меню или командой /help.",
        reply_markup=main_menu()
    )

print("Бот запущен...")
bot.polling(none_stop=True)