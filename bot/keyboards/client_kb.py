from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.database.models import Service

def get_main_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🗓 Записаться", callback_data="book_appointment"))
    builder.row(InlineKeyboardButton(text="💇‍♀️ Услуги и цены", callback_data="view_services"))
    builder.row(InlineKeyboardButton(text="🤖 Спросить помощника", callback_data="ask_ai"))
    builder.row(InlineKeyboardButton(text="📞 Связаться с специалистом", callback_data="contact_master"))
    builder.row(InlineKeyboardButton(text="👤 Мои записи", callback_data="my_appointments"))
    return builder.as_markup()

def get_services_list(services: list[Service], booking: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        cb_data = f"select_service_{s.id}" if booking else f"info_service_{s.id}"
        builder.row(InlineKeyboardButton(text=f"{s.name} - {s.price}₽", callback_data=cb_data))

    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_main"))
    return builder.as_markup()

def get_cancel_booking() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Отменить запись", callback_data="cancel_booking"))
    return builder.as_markup()

def get_confirmation_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_booking_yes"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="confirm_booking_no")
    )
    return builder.as_markup()
