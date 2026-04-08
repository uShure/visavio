from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta

def booking_services_kb(services) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        builder.row(InlineKeyboardButton(text=f"{s.name} ({s.price}₽)", callback_data=f"book_service_{s.id}"))
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu"))
    return builder.as_markup()

def booking_dates_kb(dates: list[str]) -> InlineKeyboardMarkup:
    """dates is a list of strings 'YYYY-MM-DD'"""
    builder = InlineKeyboardBuilder()
    for date_str in dates:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        display_date = dt.strftime("%d.%m")
        builder.button(text=display_date, callback_data=f"book_date_{date_str}")

    # 3 columns for dates
    builder.adjust(3)
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="booking_start"))
    return builder.as_markup()

def booking_times_kb(times: list[str], date_str: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for time_str in times:
        builder.button(text=time_str, callback_data=f"book_time_{time_str}")

    # 4 columns for times
    builder.adjust(4)
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data=f"book_service_selected_again")) # Simplified navigation for MVP
    return builder.as_markup()

def confirm_booking_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✅ Подтвердить", callback_data="book_confirm"))
    builder.row(InlineKeyboardButton(text="❌ Отменить", callback_data="main_menu"))
    return builder.as_markup()
