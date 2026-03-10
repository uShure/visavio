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

def get_admin_services_menu(services) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        builder.row(
            InlineKeyboardButton(text=f"✏️ {s.name}", callback_data=f"admin_edit_service_{s.id}"),
            InlineKeyboardButton(text=f"❌", callback_data=f"admin_delete_service_{s.id}")
        )
    builder.row(InlineKeyboardButton(text="➕ Добавить услугу", callback_data="admin_add_service"))
    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_admin_edit_service_menu(service_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Изменить название", callback_data=f"admin_edit_service_name_{service_id}"))
    builder.row(InlineKeyboardButton(text="Изменить описание", callback_data=f"admin_edit_service_desc_{service_id}"))
    builder.row(InlineKeyboardButton(text="Изменить цену", callback_data=f"admin_edit_service_price_{service_id}"))
    builder.row(InlineKeyboardButton(text="Изменить длительность", callback_data=f"admin_edit_service_dur_{service_id}"))
    builder.row(InlineKeyboardButton(text="🔙 Назад к услугам", callback_data="admin_services"))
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

def get_crm_users_list(users, page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    items_per_page = 10
    start = page * items_per_page
    end = start + items_per_page

    for u in users[start:end]:
        builder.row(InlineKeyboardButton(text=f"👤 {u.name}", callback_data=f"admin_crm_user_{u.id}"))

    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"admin_crm_page_{page-1}"))
    if end < len(users):
        nav_buttons.append(InlineKeyboardButton(text="Вперед ➡️", callback_data=f"admin_crm_page_{page+1}"))

    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main"))
    return builder.as_markup()

def get_crm_user_details() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙 К списку клиентов", callback_data="admin_crm"))
    return builder.as_markup()
