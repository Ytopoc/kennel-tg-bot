import telebot
from telebot import types
import os
from data_prep.views import view_dog, get_all_dogs
from data_prep.add_dogs import add_dog
from data_prep.edit import edit_el
from data_prep.delete_dogs import delete_dog
from sikretiki import ADMINS_SEC, Token

bot = telebot.TeleBot(Token)
ADMINS = ADMINS_SEC

# Поля для редагування
FIELDS = [
    ("Кличка / Dog name", "dog_name"),
    ("Повне ім'я / Full name", "full_name"),
    ("Дата народження / Birthday", "birthday"),
    ("Країна народження / Country of birth", "country_birth"),
    ("Пол / Sex", "sex"),
    ("Окрас / Color", "color"),
    ("Титули / Championship", "championship"),
    ("Test DNK PLL", "test_dnk_pll"),
    ("Посилання на родовід / Pedigree link", "pedigree_link"),
    ("Google Drive link", "google_drive_link"),
    ("Фото собаки / Dog photo", "photo_dog"),
    ("Фото родоводу / Pedigree photo", "photo_pedigree"),
]

#  Головне меню 
def main_menu_markup(user_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        types.KeyboardButton('Усі собачки'),
        types.KeyboardButton('Facebook')
    )
    markup.row(
        types.KeyboardButton('Течкі'),
        types.KeyboardButton('Вакцинації')
    )
    if user_id in ADMINS:
        markup.add(types.KeyboardButton('Адмінка'))
    return markup

# Старт / повернення в головне меню 
@bot.message_handler(commands=['start'])
def start(msg):
    bot.send_message(
        msg.chat.id,
        f"Привіт, {msg.from_user.first_name}! 👋\n\nЛаскаво просимо до бази даних собак! 🐕\n\nОберіть потрібний розділ:",
        reply_markup=main_menu_markup(msg.from_user.id)
    )

# /help 
@bot.message_handler(commands=['help'])
def help_command(msg):
    help_text = """
ℹ️ **Доступні команди:**

/start - Початок роботи з ботом
/help - Довідка

📋 **Основні функції:**
- Перегляд всіх собак
- Інформація про течки та вакцинації
- Для адміністраторів: додавання, редагування та видалення собак

🐾 **Як користуватися:**
Просто натискайте на кнопки в меню для навігації!
    """
    bot.send_message(msg.chat.id, help_text, parse_mode="Markdown")

#Основний хендлер для всіх повідомлень
@bot.message_handler(func=lambda msg: True)
def main_menu(msg):
    user_id = msg.from_user.id
    
    if msg.text == "Назад":
        bot.send_message(
            msg.chat.id,
            "Повернулися в головне меню:",
            reply_markup=main_menu_markup(user_id)
        )
        return

    # ГОЛОВНЕ МЕНЮ
    if msg.text == 'Усі собачки':
        dogs = get_all_dogs()
        if not dogs:
            bot.send_message(msg.chat.id, "Собачок поки що немає 😢")
            return
        markup = types.InlineKeyboardMarkup()
        for dog in dogs:
            markup.add(types.InlineKeyboardButton(dog, callback_data=f"dog_{dog}"))
        bot.send_message(msg.chat.id, "Вибери собаку:", reply_markup=markup)

    elif msg.text == 'Facebook':
        bot.send_message(msg.chat.id, "https://www.facebook.com/maskahunter")

    elif msg.text == 'Течкі':
        bot.send_message(
            msg.chat.id,
            "Ось посилання на таблицю Течкі:\nhttps://docs.google.com/spreadsheets/d/1vTxeRplPlM5sr3u4QJaRwYsf_mm67R4r/edit?usp=sharing&ouid=106729638688328420602&rtpof=true&sd=true"
        )

    elif msg.text == 'Вакцинації':
        bot.send_message(
            msg.chat.id,
            "Ось посилання на таблицю Вакцинацій:\nhttps://docs.google.com/spreadsheets/d/1xy723883Ha8GiWEDSJKHL2wrQJDj1j6D/edit?usp=sharing&ouid=106729638688328420602&rtpof=true&sd=true"
        )

    elif msg.text == 'Адмінка':
        if user_id not in ADMINS:
            bot.send_message(msg.chat.id, "❌ У вас немає доступу до адмінки.")
            return
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton('Додати собаку'))
        markup.add(types.KeyboardButton('Відредагувати собаку'))
        markup.add(types.KeyboardButton('Видалити собаку'))
        markup.add(types.KeyboardButton('Назад'))
        bot.send_message(msg.chat.id, "Вітаю в адмінці!", reply_markup=markup)

    # АДМІНСЬКІ ФУНКЦІЇ
    elif msg.text == 'Додати собаку':
        if user_id not in ADMINS:
            bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
            return
        
        back_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back_markup.add(types.KeyboardButton('Назад'))
        
        msg_ = bot.send_message(msg.chat.id, "Напиши кличку собаки:", reply_markup=back_markup)
        bot.register_next_step_handler(msg_, process_dog_name)

    elif msg.text == 'Відредагувати собаку':
        if user_id not in ADMINS:
            bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
            return
        dogs = get_all_dogs()
        if not dogs:
            bot.send_message(msg.chat.id, "Собачок поки що немає 😢")
            return
        markup = types.InlineKeyboardMarkup()
        for dog in dogs:
            markup.add(types.InlineKeyboardButton(dog, callback_data=f"edit_dog|{dog}"))
        bot.send_message(msg.chat.id, "Виберіть собаку для редагування:", reply_markup=markup)

    elif msg.text == 'Видалити собаку':
        if user_id not in ADMINS:
            bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
            return
        dogs = get_all_dogs()
        if not dogs:
            bot.send_message(msg.chat.id, "Собачок поки що немає 😢")
            return
        markup = types.InlineKeyboardMarkup()
        for dog in dogs:
            markup.add(types.InlineKeyboardButton(dog, callback_data=f"delete_dog_{dog}"))
        bot.send_message(msg.chat.id, "Виберіть собаку для видалення:", reply_markup=markup)

# ДОДАВАННЯ СОБАК
def process_dog_name(msg):
    if msg.text == "Назад":
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    if msg.from_user.id not in ADMINS:
        bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    dog_name = msg.text.strip()
    if not dog_name:
        msg_ = bot.send_message(msg.chat.id, "❌ Кличка не може бути порожньою. Спробуй ще раз:")
        bot.register_next_step_handler(msg_, process_dog_name)
        return
    
    back_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_markup.add(types.KeyboardButton('Назад'))
    
    msg_ = bot.send_message(msg.chat.id, "Дай лінк на родовід, або якщо нема, напиши '-'", reply_markup=back_markup)
    bot.register_next_step_handler(msg_, process_dog_link, dog_name)

def process_dog_link(msg, dog_name):
    if msg.text == "Назад":
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    if msg.from_user.id not in ADMINS:
        bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    link = msg.text.strip()
    if link == "-":
        link = None
    result = add_dog(dog_name, link)
    bot.send_message(msg.chat.id, result)
    bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))

# ПЕРЕГЛЯД СОБАК
@bot.callback_query_handler(func=lambda call: call.data.startswith("dog_"))
def callback_dog(call):
    dog_name = call.data[4:]
    res = view_dog(dog_name)
    if isinstance(res, str):
        bot.send_message(call.message.chat.id, res)
        return
    text, photo_dog, photo_pedigree = res
    media = []
    if photo_dog and os.path.exists(photo_dog):
        media.append(types.InputMediaPhoto(open(photo_dog, 'rb')))
    if photo_pedigree and os.path.exists(photo_pedigree):
        media.append(types.InputMediaPhoto(open(photo_pedigree, 'rb')))
    if media:
        bot.send_media_group(call.message.chat.id, media)
    bot.send_message(call.message.chat.id, text, parse_mode="HTML")
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)

# ВИДАЛЕННЯ СОБАК
@bot.callback_query_handler(func=lambda call: call.data.startswith("delete_dog_"))
def confirm_delete_dog(call):
    if call.from_user.id not in ADMINS:
        bot.answer_callback_query(call.id, "❌ У вас немає доступу до цієї функції.", show_alert=True)
        return
        
    dog_name = call.data[len("delete_dog_"):]
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("Так", callback_data=f"delete_yes_{dog_name}"),
        types.InlineKeyboardButton("Ні", callback_data=f"delete_no_{dog_name}")
    )
    bot.send_message(call.message.chat.id,
                     f"Ви точно хочете видалити собаку '{dog_name}'?",
                     reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("delete_yes_") or call.data.startswith("delete_no_"))
def handle_delete_decision(call):
    if call.from_user.id not in ADMINS:
        bot.answer_callback_query(call.id, "❌ У вас немає доступу до цієї функції.", show_alert=True)
        return
        
    dog_name = call.data.split("_")[-1]
    if call.data.startswith("delete_no_"):
        bot.send_message(call.message.chat.id, f"Видалення собаки '{dog_name}' скасовано ✅")
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        return
    msg = delete_dog(dog_name)
    bot.send_message(call.message.chat.id, msg)
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)

# РЕДАГУВАННЯ СОБАК
@bot.callback_query_handler(func=lambda call: call.data.startswith("edit_dog|"))
def edit_dog_select(call):
    if call.from_user.id not in ADMINS:
        bot.answer_callback_query(call.id, "❌ У вас немає доступу до цієї функції.", show_alert=True)
        return
        
    _, dog_name = call.data.split("|", 1)
    
    bot.delete_message(call.message.chat.id, call.message.message_id)
    
    res = view_dog(dog_name)
    if isinstance(res, str):
        bot.send_message(call.message.chat.id, res)
        return

    text, photo_dog, photo_pedigree = res

    media = []
    if photo_dog and os.path.exists(photo_dog):
        media.append(types.InputMediaPhoto(open(photo_dog, 'rb')))
    if photo_pedigree and os.path.exists(photo_pedigree):
        media.append(types.InputMediaPhoto(open(photo_pedigree, 'rb')))

    if media:
        bot.send_media_group(call.message.chat.id, media)
    
    # Відправлення інформації про собаку
    markup = types.InlineKeyboardMarkup()
    for label, field in FIELDS:
        markup.add(types.InlineKeyboardButton(label, callback_data=f"edit_field|{field}|{dog_name}"))
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_edit_list"))
    
    bot.send_message(call.message.chat.id, f"{text}\n\n🔧 <b>Виберіть поле для редагування:</b>", 
                     parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "back_to_edit_list")
def back_to_edit_list(call):
    """Повернення до списку собак для редагування"""
    if call.from_user.id not in ADMINS:
        bot.answer_callback_query(call.id, "❌ У вас немає доступу до цієї функції.", show_alert=True)
        return
        
    bot.delete_message(call.message.chat.id, call.message.message_id)
    
    dogs = get_all_dogs()
    if not dogs:
        bot.send_message(call.message.chat.id, "Собачок поки що немає 😢")
        return
        
    markup = types.InlineKeyboardMarkup()
    for dog in dogs:
        markup.add(types.InlineKeyboardButton(dog, callback_data=f"edit_dog|{dog}"))
    bot.send_message(call.message.chat.id, "Виберіть собаку для редагування:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("edit_field|"))
def edit_field_request(call):
    if call.from_user.id not in ADMINS:
        bot.answer_callback_query(call.id, "❌ У вас немає доступу до цієї функції.", show_alert=True)
        return
        
    _, field, dog_name = call.data.split("|")
    
    bot.delete_message(call.message.chat.id, call.message.message_id)
    
    if field in ("photo_dog", "photo_pedigree"):
        msg = bot.send_message(call.message.chat.id, f"📸 Надішліть нове фото для '{field}' собаки '{dog_name}':")
        bot.register_next_step_handler(msg, save_new_photo, dog_name, field, call.message.message_id)
    else:
        msg = bot.send_message(call.message.chat.id, f"✏️ Введіть нове значення для '{field}' для собаки '{dog_name}':")
        bot.register_next_step_handler(msg, edit_field_save, dog_name, field, call.message.message_id)

def save_new_photo(msg, dog_name, field, original_message_id):
    # Перевірка кнопки "Назад"
    if msg.text == "Назад":
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    if msg.from_user.id not in ADMINS:
        bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    if msg.content_type != 'photo':
        bot.send_message(msg.chat.id, "❌ Будь ласка, надішліть саме фото.")
        return

    file_id = msg.photo[-1].file_id
    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    # Шлях до файлу
    if field == "photo_dog":
        file_path = os.path.join("photo/dogs/", f"{dog_name}.png")
    else:  # photo_pedigree
        file_path = os.path.join("photo/dogs/", f"{dog_name}_pedigree.png")

    if os.path.exists(file_path):
        os.remove(file_path)

    with open(file_path, "wb") as f:
        f.write(downloaded_file)

    edit_el(dog_name, field, file_path)

    try:
        bot.delete_message(msg.chat.id, original_message_id)
    except:
        pass
    
    try:
        bot.delete_message(msg.chat.id, msg.message_id - 1)
    except:
        pass

    bot.send_message(msg.chat.id, f"✅ Фото для '{dog_name}' успішно оновлено!")

    show_updated_dog_with_edit_buttons(msg.chat.id, dog_name)

def edit_field_save(msg, original_dog_name, field, original_message_id):
    if msg.text == "Назад":
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    if msg.from_user.id not in ADMINS:
        bot.send_message(msg.chat.id, "❌ У вас немає доступу до цієї функції.")
        bot.send_message(msg.chat.id, "Повернулися в головне меню:", reply_markup=main_menu_markup(msg.from_user.id))
        return
        
    new_value = msg.text.strip()
    if not new_value:
        bot.send_message(msg.chat.id, "❌ Значення не може бути порожнім. Спробуйте ще раз.")
        return

    current_dog_name = original_dog_name
    result = edit_el(original_dog_name, field, new_value)
    
    try:
        bot.delete_message(msg.chat.id, original_message_id)
    except:
        pass
    
    try:
        bot.delete_message(msg.chat.id, msg.message_id - 1)
    except:
        pass

    bot.send_message(msg.chat.id, result)

    if field == "dog_name":
        current_dog_name = new_value
    else:
        current_dog_name = original_dog_name

    import time
    time.sleep(0.5)

    show_updated_dog_with_edit_buttons(msg.chat.id, current_dog_name)

def show_updated_dog_with_edit_buttons(chat_id, dog_name):
    """Функція для відображення оновленої інформації про собаку з кнопками редагування"""
    res = view_dog(dog_name)
    if isinstance(res, str):
        bot.send_message(chat_id, res)
        return

    text, photo_dog, photo_pedigree = res
    media = []
    if photo_dog and os.path.exists(photo_dog):
        media.append(types.InputMediaPhoto(open(photo_dog, 'rb')))
    if photo_pedigree and os.path.exists(photo_pedigree):
        media.append(types.InputMediaPhoto(open(photo_pedigree, 'rb')))

    if media:
        bot.send_media_group(chat_id, media)
    
    # Відправлення інформації про собаку
    markup = types.InlineKeyboardMarkup()
    for label, field in FIELDS:
        markup.add(types.InlineKeyboardButton(label, callback_data=f"edit_field|{field}|{dog_name}"))
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_edit_list"))
    
    bot.send_message(chat_id, f"{text}\n\n🔧 <b>Виберіть поле для редагування:</b>", 
                     parse_mode="HTML", reply_markup=markup)

#  Запуск бота 
if __name__ == "__main__":
    print("Бот запущений...")
    bot.polling(none_stop=True)