[Українська](README.md) | [**English**](README.en.md)

# kennel-bot

A Telegram bot for managing a dog kennel database. It auto-parses pedigrees from [rodovody.com](https://rodovody.com), stores records and photos in a local SQLite database, renders bilingual (UA/EN) dog cards, and exposes a role-restricted admin panel.

---

## Tech stack

- **Python 3** + [pyTelegramBotAPI](https://pypi.org/project/pyTelegramBotAPI/) - bot logic and Telegram handlers.
- **SQLite** - local storage for dog records.
- **requests + BeautifulSoup4 + lxml** - HTML scraping of pedigree pages.
- **Selenium + Edge WebDriver + Pillow** - automatic pedigree-table screenshots and cropping.
- **deep-translator** - on-the-fly UA/EN translation via Google Translate.
- **python-dotenv** - loads secrets from `.env`.

## Features

- Browse the full list of dogs and view detailed cards (call name, full name, birthday, country, sex, color, championships, DNA PLL test, pedigree and Google Drive links).
- Bilingual output (Ukrainian + English) with automatic translation.
- Automatic data and photo scraping from rodovody.com by URL.
- Automatic pedigree-table screenshot via Selenium + Edge WebDriver.
- Admin panel restricted by Telegram `user_id`: add, edit any field, replace photos, delete (with confirmation).
- Secrets protected via `.env` + `.gitignore`.

## Project layout

```
.
├── main.py                # Entry point, Telegram handlers
├── sikretiki.py           # Loads secrets from .env
├── .env.example           # Secrets template
├── requirements.txt       # Python dependencies
├── data_prep/
│   ├── add_dogs.py        # Insert dogs (+ table bootstrap)
│   ├── delete_dogs.py     # Remove dogs
│   ├── edit.py            # Edit fields
│   ├── views.py           # Render cards + translate
│   ├── pars.py            # rodovody.com parser
│   └── pedigree.py        # Pedigree-table screenshot
├── photo/dogs/            # Dog and pedigree photos (git-ignored)
└── Driver/
    └── msedgedriver.exe   # Edge WebDriver (local)
```

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv env
   # Windows
   env\Scripts\activate
   # Linux/macOS
   source env/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure secrets.** Copy `.env.example` to `.env` and fill in:
   ```env
   BOT_TOKEN=your_token_from_BotFather
   ADMINS_SEC=123456789,987654321
   ```
   - `BOT_TOKEN` - bot token from [@BotFather](https://t.me/BotFather).
   - `ADMINS_SEC` - comma-separated Telegram `user_id`s of admins (use [@userinfobot](https://t.me/userinfobot) to find yours).

5. **Install Microsoft Edge** and place `msedgedriver.exe` into the `Driver/` folder. The driver version must match the browser.
   Download: <https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/>.
   If you'd rather use Chrome/Firefox, edit [data_prep/pedigree.py](data_prep/pedigree.py) to use the corresponding driver.

## Running

```bash
python main.py
```

You should see `Бот запущений...` in the console. Open the bot in Telegram and send `/start`.

## Security

- Never commit `.env` - it is already excluded by `.gitignore`.
- If your bot token was ever exposed publicly, **regenerate it** via [@BotFather](https://t.me/BotFather) (`/revoke`).
- The local database and photos are also git-ignored as user data.

## License

Educational project.
