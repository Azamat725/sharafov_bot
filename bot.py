import telebot
from telebot import types
import time

# -------------------- НАСТРОЙКИ --------------------
import os

TOKEN = os.getenv("BOT_TOKEN")

ADMIN_GROUP_ID = -1003871064100

ADDRESS = "📍 Манзил:\nШота Руставели 71\nМўлжал: XFit fitness zali"
PRICE = (
    "💰 НАРХЛАР:\n\n"
    "🏋️‍♂️ Мураббий хизматлари:\n"
    "💵 300$ / 1 ой\n\n"
    "Ичига қуйидагилар киради:\n"
    "✅ Анализ топшириш бўйича йўриқнома\n"
    "✅ Анализларни текшириш ва даво режаси\n\n"
    "⚠️ Витаминлар расходлари спорт магазинига, Анализлар расходлари клиникага алоҳида тўланади\n\n"
    "💊 Витаминлар рўйхати ва қабул қилиш тартиби - ⚠️ Алоҳида тўлов\n\n"
    "🏢 Зал абонементи:\n"
    "📅 1 ой — 2 394 000 сўм\n"
    "📅 6 ой — 8 200 000 сўм\n"
    "🔥 Chegirma — 6 500 000 сўм\n"
)
WORK_HOURS = "🕒 Иш вақти:\nСешанба, Пайшанба, Шанба кунлари\n07:30 – 23:00"
PHONE = "📞 Тренер билан боғланиш:\n+998 91-511-18-88"

LATITUDE = 41.272574
LONGITUDE = 69.239941

GYM_PHOTOS = ["gym1.jpg", "gym2.jpg"]

PROGRAM_40_SUCCESS = "✅ Сиз 40 кунлик дастурга ёзилдингиз!\nТренер тез орада сиз билан боғланади 💪"

user_state = {}
user_messages = {}

bot = telebot.TeleBot(TOKEN)

# -------------------- КНОПКИ --------------------
markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
buttons = [
    "📍 Манзил", "💰 Нарх",
    "🕒 Иш вақти", "📅 Ёзилиш",
    "📞 Тренер билан боғланиш",
    "📍 Локация", "📸 Зал фотолари",
    "🔥 40 кунлик қатнашиш",
    "🧪 Анализлар руйхати"
]
markup.add(*buttons)

goal_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
goal_markup.add("Вазн ташлаш", "Вазн ошириш", "Формада колиш")

# -------------------- START --------------------
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "👋 Assalomu aleykum!\n\n"
        "Fitness Formulasiga xush kelibsiz ✅\n\n"
        "Man Fitness Formula admini bo’laman. Szga qo’limdan kegancha savollarzga javob beraman😊 Oflayn/onlayn mashg’ulotlarimiz bor!\n"
        "👇 Kerakli bo‘limni tanlang:",
        reply_markup=markup
    )

# -------------------- ОСНОВНОЙ ОБРАБОТЧИК --------------------
@bot.message_handler(content_types=['text'])
def handle_message(message):

    if not message.text:
        return

    if message.text.startswith('/'):
        return

    text = message.text.lower()
    user_id = message.chat.id

    # ---------- 40 КУН ----------
    if user_id in user_state and isinstance(user_state[user_id], dict) and "step" in user_state[user_id]:
        state = user_state[user_id]

        if state["step"] == "name_40":
            state["name"] = message.text
            state["step"] = "phone_40"
            bot.send_message(user_id, "📞 Телефон рақамингизни ёзинг:")
            return

        elif state["step"] == "phone_40":
            state["phone"] = message.text
            state["step"] = "time_40"
            bot.send_message(user_id, "⏰ Қайси вақт сизга қулай?")
            return

        elif state["step"] == "time_40":
            state["time"] = message.text
            state["step"] = "goal_40"
            bot.send_message(user_id, "🎯 Мақсадингиз?", reply_markup=goal_markup)
            return

        elif state["step"] == "goal_40":
            state["goal"] = message.text

            try:
                msg = bot.send_message(
                    ADMIN_GROUP_ID,
                    f"🔥 40 КУНЛИК:\n\n👤 {state['name']}\n📞 {state['phone']}\n⏰ {state['time']}\n🎯 {state['goal']}"
                )
                user_messages[msg.message_id] = user_id
            except Exception as e:
                print("Ошибка:", e)

            bot.send_message(user_id, PROGRAM_40_SUCCESS, reply_markup=markup)
            del user_state[user_id]
            return

    # ---------- ПРОСТАЯ ЗАПИСЬ ----------
    if user_id in user_state and user_state[user_id] == "name":
        user_state[user_id] = {"name": message.text, "step": "phone"}
        bot.send_message(user_id, "📞 Телефон рақамингизни ёзинг:")
        return

    elif user_id in user_state and user_state[user_id].get("step") == "phone":
        user_state[user_id]["phone"] = message.text
        user_state[user_id]["step"] = "time"
        bot.send_message(user_id, "⏰ Қайси вақт сизга қулай?")
        return

    elif user_id in user_state and user_state[user_id].get("step") == "time":
        user_state[user_id]["time"] = message.text
        user_state[user_id]["step"] = "goal"
        bot.send_message(user_id, "🎯 Мақсадингиз?", reply_markup=goal_markup)
        return

    elif user_id in user_state and user_state[user_id].get("step") == "goal":
        data = user_state[user_id]

        try:
            msg = bot.send_message(
                ADMIN_GROUP_ID,
                f"🆕 Мижоз:\n\n👤 {data['name']}\n📞 {data['phone']}\n⏰ {data['time']}\n🎯 {message.text}"
            )
            user_messages[msg.message_id] = user_id
        except Exception as e:
            print("Ошибка:", e)

        bot.send_message(user_id, "✅ Сиз ёзилдингиз!", reply_markup=markup)
        del user_state[user_id]
        return

    # ---------- МЕНЮ ----------
    if "манзил" in text:
        bot.send_message(user_id, ADDRESS, reply_markup=markup)

    elif "нарх" in text:
        bot.send_message(user_id, PRICE, reply_markup=markup)

    elif "вақт" in text:
        bot.send_message(user_id, WORK_HOURS, reply_markup=markup)

    elif "ёзилиш" in text:
        user_state[user_id] = "name"
        bot.send_message(user_id, "👤 Исмингизни ёзинг:", reply_markup=types.ReplyKeyboardRemove())

    elif "тренер" in text:
        bot.send_message(user_id, PHONE, reply_markup=markup)

    elif "локация" in text:
        bot.send_location(user_id, LATITUDE, LONGITUDE)
        bot.send_message(user_id, ADDRESS, reply_markup=markup)

    elif "фото" in text:
        for photo in GYM_PHOTOS:
            try:
                bot.send_photo(user_id, open(photo, "rb"))
            except:
                print("Фото топилмади:", photo)

    elif "40 кун" in text:
        user_state[user_id] = {"step": "name_40"}
        bot.send_message(user_id, "👤 Исмингизни ёзинг:", reply_markup=types.ReplyKeyboardRemove())

    elif "анализ" in text:
        bot.send_message(user_id, "🧪 Индивидуал юборилади", reply_markup=markup)

    else:
        bot.send_message(user_id, "❓ Саволингиз юборилди", reply_markup=markup)

        try:
            msg = bot.send_message(
                ADMIN_GROUP_ID,
                f"📩 Савол:\n{message.text}"
            )
            user_messages[msg.message_id] = user_id
        except Exception as e:
            print("Ошибка:", e)

# -------------------- ОТВЕТ ИЗ ГРУППЫ --------------------
@bot.message_handler(func=lambda message: message.chat.id == ADMIN_GROUP_ID)
def group_reply(message):

    if message.reply_to_message:
        msg_id = message.reply_to_message.message_id

        if msg_id in user_messages:
            bot.send_message(user_messages[msg_id], f"💬 {message.text}")

# -------------------- ЗАПУСК --------------------
while True:
    try:
        print("Бот запущен...")
        bot.polling(none_stop=True)
    except Exception as e:
        print("Ошибка polling:", e)
        time.sleep(3)