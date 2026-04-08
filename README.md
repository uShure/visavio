# Service Booking Telegram Bot

An asynchronous, feature-rich Telegram Bot for booking services, built with Python 3.11+, Aiogram 3.x, SQLAlchemy, APScheduler, and OpenRouter AI.

## Features

- **Client Flow:**
  - View services and prices.
  - Interactive booking flow (select service, date, time).
  - AI Assistant powered by OpenRouter (context-aware, conversational).
  - Direct communication with the master/admin.
  - View upcoming appointments.

- **Admin Flow:**
  - Full CRUD for services (add, edit price, toggle visibility).
  - View daily and weekly schedules.
  - Cancel appointments with automatic client notification.
  - CRM to view clients and their booking history.
  - Broadcast messages to all clients.
  - Direct reply to client messages.

- **System:**
  - Automated 24-hour and 2-hour appointment reminders.
  - Instant admin notifications on booking changes.
  - SQLite database for MVP.
  - MarkdownV2 interface with emojis.

## Prerequisites

- Python 3.11 or higher
- A Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- An OpenRouter API Key

## Setup and Installation

1. **Clone the repository or navigate to the project directory.**

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Linux/macOS
   # venv\Scripts\activate   # On Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables:**
   - Rename `.env.example` to `.env`.
   - Open `.env` and fill in your credentials:
     ```env
     BOT_TOKEN=your_telegram_bot_token_here
     ADMIN_IDS=123456789,987654321  # Comma-separated list of admin Telegram IDs
     DATABASE_URL=sqlite+aiosqlite:///bot.db
     OPENROUTER_API_KEY=your_openrouter_api_key_here
     AI_MODEL=openai/gpt-3.5-turbo
     TIMEZONE=Europe/Moscow
     ```

## Running the Bot

Start the bot with the following command:

```bash
python -m bot.main
```

The database (`bot.db`) will be initialized automatically on the first run.

## Project Structure

- `bot/main.py`: Entry point, APScheduler, and Aiogram setup.
- `bot/config.py`: Environment variable loading (Pydantic Settings).
- `bot/database/`: SQLAlchemy models and async database initialization.
- `bot/handlers/`:
  - `client.py`: Handlers for the user interaction and booking flow.
  - `admin.py`: Handlers for the admin panel and CRM.
- `bot/keyboards/`: Inline keyboard builders.
- `bot/services/`:
  - `ai.py`: OpenRouter integration with context memory.
  - `scheduler.py`: Logic for appointment reminders.
- `bot/utils/`: Text formatting and escaping utilities.
