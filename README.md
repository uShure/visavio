# Telegram Booking Bot

A complete, asynchronous Telegram bot for booking online services, featuring an AI assistant integration via OpenRouter API, administrative panels, and appointment scheduling.

## Tech Stack
- **Python:** 3.11+
- **Framework:** Aiogram 3.x
- **Database:** SQLAlchemy (async), aiosqlite (SQLite for MVP)
- **Task Scheduler:** APScheduler
- **AI Integration:** OpenRouter API

## Prerequisites
- Python 3.11 or higher
- A Telegram bot token obtained from [@BotFather](https://t.me/BotFather)
- An API key from OpenRouter

## Setup Instructions

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   cd path/to/project
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and fill in your details:
   - `BOT_TOKEN`: Your Telegram bot token.
   - `OPENROUTER_API_KEY`: Your OpenRouter API key.
   - `ADMIN_IDS`: A comma-separated list of Telegram User IDs that should have admin access.
   - `DATABASE_URL`: Database connection string (defaults to `sqlite+aiosqlite:///bot.db`).

## Running the Bot

To start the bot, run the following command from the root directory:

```bash
python -m bot.main
```

The database tables will be created automatically on the first run.
