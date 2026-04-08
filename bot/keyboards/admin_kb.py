from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def admin_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📝 Управление услугами", callback_data="admin_services"))
    builder.row(InlineKeyboardButton(text="📅 Расписание (Сегодня)", callback_data="admin_schedule_today"))
    builder.row(InlineKeyboardButton(text="📅 Расписание (Неделя)", callback_data="admin_schedule_week"))
    builder.row(InlineKeyboardButton(text="👥 Клиенты (CRM)", callback_data="admin_crm"))
    builder.row(InlineKeyboardButton(text="📨 Массовая рассылка", callback_data="admin_broadcast"))
    return builder.as_markup()

def admin_services_kb(services) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ Добавить услугу", callback_data="admin_add_service"))
    for s in services:
        status = "✅" if s.is_active else "❌"
        builder.row(InlineKeyboardButton(text=f"{status} {s.name}", callback_data=f"admin_edit_service_{s.id}"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-меню", callback_data="admin_menu"))
    return builder.as_markup()

def admin_edit_service_kb(service_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✏️ Изменить цену", callback_data=f"admin_set_price_{service_id}"))
    builder.row(InlineKeyboardButton(text="🔄 Вкл/Выкл", callback_data=f"admin_toggle_service_{service_id}"))
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="admin_services"))
    return builder.as_markup()

def admin_schedule_kb(appointments) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for apt, srv, usr in appointments:
        btn_text = f"{apt.datetime_start.strftime('%d.%m %H:%M')} | {usr.full_name} | {srv.name}"
        builder.row(InlineKeyboardButton(text=btn_text, callback_data=f"admin_apt_details_{apt.id}"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-меню", callback_data="admin_menu"))
    return builder.as_markup()

def admin_apt_details_kb(apt_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="❌ Отменить запись", callback_data=f"admin_cancel_apt_{apt_id}"))
    builder.row(InlineKeyboardButton(text="🔙 К расписанию", callback_data="admin_schedule_today"))
    return builder.as_markup()

def admin_crm_kb(users) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for usr in users:
        builder.row(InlineKeyboardButton(text=f"{usr.full_name} (@{usr.username or 'без_юзернейма'})", callback_data=f"admin_user_history_{usr.id}"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-меню", callback_data="admin_menu"))
    return builder.as_markup()

def admin_user_history_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙 Назад в CRM", callback_data="admin_crm"))
    return builder.as_markup()
