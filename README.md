# Telegram Booking Bot

A complex, asynchronous Telegram bot for service booking built with Python 3.11+, Aiogram 3.x, SQLAlchemy (asyncio), APScheduler, and OpenRouter API.

## Requirements

- Python 3.11+
- pip

## Installation

1. Clone the repository and navigate to the project root.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy the example environment file and configure it:
   ```bash
   cp .env.example .env
   ```
4. Open `.env` and fill in your actual credentials:
   - `BOT_TOKEN`: Your Telegram Bot Token from BotFather.
   - `ADMIN_IDS`: Comma-separated list of admin Telegram IDs.
   - `OPENROUTER_API_KEY`: Your OpenRouter API Key.
   - `DB_URL`: SQLite connection string (e.g., `sqlite+aiosqlite:///bot.db`).
   - `TIMEZONE`: Timezone for APScheduler (e.g., `Europe/Moscow`).

## Running the Bot

Start the bot using Python:
```bash
python -m bot.main
```
