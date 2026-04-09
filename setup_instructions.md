# Инструкция по запуску Telegram-бота онлайн-записи

Данный бот разработан на базе асинхронного фреймворка Aiogram 3.x, использует SQLAlchemy (SQLite/PostgreSQL) для работы с БД и OpenRouter API для ИИ-помощника.

## 1. Установка зависимостей

Убедитесь, что у вас установлен **Python 3.11+**.

```bash
# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate  # Для Linux/macOS
# venv\Scripts\activate   # Для Windows

# Установите зависимости
pip install -r requirements.txt
```

## 2. Настройка конфигурации (.env)

Создайте файл `.env` в корневой директории проекта и скопируйте в него содержимое из `.env.example`.

```env
BOT_TOKEN=ваш_токен_бота_от_BotFather
ADMIN_ID=ваш_telegram_id
OPENROUTER_API_KEY=ваш_ключ_от_openrouter
DB_URL=sqlite+aiosqlite:///data.db
```
*   `BOT_TOKEN`: Получите у [@BotFather](https://t.me/BotFather).
*   `ADMIN_ID`: Узнайте свой числовой Telegram ID (например, через бота @userinfobot).
*   `OPENROUTER_API_KEY`: Получите ключ на сайте [OpenRouter](https://openrouter.ai/).
*   `DB_URL`: Строка подключения к БД. По умолчанию используется SQLite (`data.db`).

## 3. Запуск бота

Перед первым запуском база данных будет автоматически инициализирована.

```bash
python -m bot.main
```

## Структура проекта

*   `bot/handlers`: Обработчики команд, кнопок и сообщений (client, admin, booking).
*   `bot/keyboards`: Клавиатуры (Inline и Reply).
*   `bot/database`: Модели БД (SQLAlchemy) и CRUD-операции.
*   `bot/services`: Внешние сервисы (APScheduler для напоминаний, OpenRouter API).
*   `bot/utils`: Вспомогательные функции (календарь, состояния FSM, логирование).
