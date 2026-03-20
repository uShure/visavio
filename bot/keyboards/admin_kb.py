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

def get_admin_services_menu(services: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        status_icon = "🟢" if s.is_active else "🔴"
        builder.row(InlineKeyboardButton(text=f"{status_icon} {s.name}", callback_data=f"admin_service_{s.id}"))
    builder.row(InlineKeyboardButton(text="➕ Добавить услугу", callback_data="admin_add_service"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_admin_service_actions(service_id: int, is_active: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    status_text = "🔴 Деактивировать" if is_active else "🟢 Активировать"
    status_action = "deactivate" if is_active else "activate"
    builder.row(InlineKeyboardButton(text=status_text, callback_data=f"admin_serv_{status_action}_{service_id}"))
    builder.row(InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"admin_serv_edit_{service_id}"))
    builder.row(InlineKeyboardButton(text="🗑 Удалить", callback_data=f"admin_serv_del_{service_id}"))
    builder.row(InlineKeyboardButton(text="🔙 К списку услуг", callback_data="admin_services"))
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

def get_cancel_admin_action() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Отменить", callback_data="admin_cancel_action"))
    return builder.as_markup()

def get_admin_crm_menu(users: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for u in users:
        builder.row(InlineKeyboardButton(text=f"{u.name} (ID: {u.id})", callback_data=f"admin_crm_user_{u.id}"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()
