from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_admin_main_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Управление услугами", callback_data="admin_services"))
    builder.row(InlineKeyboardButton(text="Управление графиком", callback_data="admin_schedule"))
    builder.row(InlineKeyboardButton(text="Просмотр записей", callback_data="admin_appointments"))
    builder.row(InlineKeyboardButton(text="Список клиентов (CRM)", callback_data="admin_crm"))
    builder.row(InlineKeyboardButton(text="Массовая рассылка", callback_data="admin_mass_mail"))
    return builder.as_markup()

def get_admin_services_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ Добавить услугу", callback_data="admin_add_service"))
    builder.row(InlineKeyboardButton(text="✏️ Изменить цену", callback_data="admin_edit_service"))
    builder.row(InlineKeyboardButton(text="🗑 Удалить услугу", callback_data="admin_delete_service"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_admin_services_list_menu(services: list, action: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        cb_data = f"admin_{action}_svc_{s.id}"
        builder.row(InlineKeyboardButton(text=f"{s.name} - {s.price}₽", callback_data=cb_data))
    builder.row(InlineKeyboardButton(text="Отмена", callback_data="admin_cancel_action"))
    return builder.as_markup()

def get_admin_schedule_days() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    buttons = [InlineKeyboardButton(text=d, callback_data=f"admin_sched_day_{i}") for i, d in enumerate(days)]
    builder.row(*buttons, width=4)
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_admin_schedule_is_working() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Рабочий", callback_data="admin_sched_work_1"),
        InlineKeyboardButton(text="❌ Выходной", callback_data="admin_sched_work_0")
    )
    builder.row(InlineKeyboardButton(text="Отмена", callback_data="admin_cancel_action"))
    return builder.as_markup()

def get_admin_appointments_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📅 На сегодня", callback_data="admin_appts_today"),
        InlineKeyboardButton(text="🗓 На неделю", callback_data="admin_appts_week")
    )
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_cancel_admin_action() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Отменить", callback_data="admin_cancel_action"))
    return builder.as_markup()
