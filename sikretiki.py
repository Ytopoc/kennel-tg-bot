"""
Завантаження секретів з .env файлу.
Loads secrets from a local .env file.

Скопіюйте .env.example у .env і заповніть свої значення.
Copy .env.example to .env and fill in your own values.
"""
import os
from dotenv import load_dotenv

load_dotenv()

Token = os.getenv("BOT_TOKEN")
if not Token:
    raise RuntimeError(
        "BOT_TOKEN не знайдено. Створіть файл .env (див. .env.example) і вкажіть BOT_TOKEN.\n"
        "BOT_TOKEN is not set. Create a .env file (see .env.example) with BOT_TOKEN."
    )

_admins_raw = os.getenv("ADMINS_SEC", "")
ADMINS_SEC = [int(x.strip()) for x in _admins_raw.split(",") if x.strip()]
if not ADMINS_SEC:
    raise RuntimeError(
        "ADMINS_SEC порожній. Додайте в .env список Telegram user_id адміністраторів через кому.\n"
        "ADMINS_SEC is empty. Add a comma-separated list of admin Telegram user IDs to .env."
    )
