[**Українська**](README.md) | [English](README.en.md)

# kennel-bot

Telegram-бот для ведення бази даних розплідника собак. Автоматично парсить родоводи з [rodovody.com](https://rodovody.com), зберігає інформацію та фото у локальній SQLite-базі, відображає двомовні картки (UA/EN) і підтримує адмін-панель з обмеженням доступу.

---

## Технологічний стек

- **Python 3** + [pyTelegramBotAPI](https://pypi.org/project/pyTelegramBotAPI/) - логіка бота та хендлери Telegram.
- **SQLite** - локальне сховище даних про собак.
- **requests + BeautifulSoup4 + lxml** - парсинг HTML-родоводу з rodovody.com.
- **Selenium + Edge WebDriver + Pillow** - автоматичний скріншот таблиці родоводу та обрізка.
- **deep-translator** - переклад полів між українською та англійською через Google Translate.
- **python-dotenv** - завантаження секретів з `.env`.

## Можливості

- Перегляд списку всіх собак та детальної картки кожної (кличка, повне ім'я, дата народження, країна, стать, окрас, титули, тест ДНК PLL, посилання на родовід та Google Drive).
- Двомовне відображення (українська + англійська) з автоматичним перекладом.
- Автоматичний парсинг даних і фото собаки з rodovody.com за посиланням.
- Автоматичний скріншот таблиці родоводу через Selenium + Edge WebDriver.
- Адмін-панель з обмеженням за `user_id`: додавання, редагування полів, заміна фото, видалення (з підтвердженням).
- Захист секретів через `.env` + `.gitignore`.

## Структура проєкту

```
.
├── main.py                # Точка входу, хендлери Telegram
├── sikretiki.py           # Завантаження секретів із .env
├── .env.example           # Приклад файлу секретів
├── requirements.txt       # Залежності Python
├── data_prep/
│   ├── add_dogs.py        # Додавання собак (+ створення таблиці)
│   ├── delete_dogs.py     # Видалення собак
│   ├── edit.py            # Редагування полів
│   ├── views.py           # Перегляд карток + переклад
│   ├── pars.py            # Парсинг rodovody.com
│   └── pedigree.py        # Скріншот таблиці родоводу
├── photo/dogs/            # Фото собак та родоводів (git-ignored)
└── Driver/
    └── msedgedriver.exe   # Edge WebDriver (локально)
```

## Встановлення

1. **Клонуйте репозиторій:**
   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```

2. **Створіть і активуйте віртуальне середовище:**
   ```bash
   python -m venv env
   # Windows
   env\Scripts\activate
   # Linux/macOS
   source env/bin/activate
   ```

3. **Встановіть залежності:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Налаштуйте секрети.** Скопіюйте `.env.example` у `.env` і заповніть:
   ```env
   BOT_TOKEN=ваш_токен_від_BotFather
   ADMINS_SEC=123456789,987654321
   ```
   - `BOT_TOKEN` - токен бота, отриманий у [@BotFather](https://t.me/BotFather).
   - `ADMINS_SEC` - Telegram `user_id` адміністраторів через кому (можна дізнатися через [@userinfobot](https://t.me/userinfobot)).

5. **Встановіть Microsoft Edge** і покладіть `msedgedriver.exe` у папку `Driver/` (версія драйвера повинна збігатися з версією браузера).
   Завантажити: <https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/>.
   Якщо ви хочете використовувати Chrome/Firefox - відредагуйте [data_prep/pedigree.py](data_prep/pedigree.py) під відповідний драйвер.

## Запуск

```bash
python main.py
```

У консолі побачите `Бот запущений...`. Відкрийте бот у Telegram і натисніть `/start`.

## Безпека

- Файл `.env` ніколи не комітьте в git - він уже в `.gitignore`.
- Якщо ваш токен потрапив у відкритий доступ - **обов'язково перегенеруйте** його через [@BotFather](https://t.me/BotFather) (`/revoke`).
- Локальна БД та фото також ігноруються git - це користувацькі дані.

## Ліцензія

Навчальний проєкт.
