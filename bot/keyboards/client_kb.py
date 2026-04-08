from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🗓 Записаться", callback_data="booking_start"))
    builder.row(InlineKeyboardButton(text="💇‍♀️ Услуги и цены", callback_data="services_list"))
    builder.row(InlineKeyboardButton(text="🤖 Спросить помощника", callback_data="ask_ai"))
    builder.row(InlineKeyboardButton(text="📞 Связаться с мастером", callback_data="contact_master"))
    builder.row(InlineKeyboardButton(text="👤 Мои записи", callback_data="my_appointments"))
    return builder.as_markup()

def cancel_action_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="cancel_action")
    return builder.as_markup()

def ai_chat_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 В главное меню", callback_data="main_menu")
    return builder.as_markup()
