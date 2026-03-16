from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.crud import add_service, get_active_services, get_all_services, get_service, update_service, get_all_active_appointments, get_all_users, cancel_appointment, get_schedule, update_schedule, get_user_appointments, get_user_by_telegram_id
from bot.database.db import get_db_session
from bot.keyboards.admin_kb import get_admin_main_menu, get_admin_services_menu, get_admin_edit_services_menu, get_admin_edit_service_options, get_cancel_admin_action, get_admin_schedule_days, get_admin_schedule_is_working, get_admin_crm_users
from bot.utils.states import AdminServiceState, AdminEditServiceState, AdminMailingState, CommunicationState, AdminScheduleState
from bot.utils.text import escape_md
from bot.config import config

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id == config.ADMIN_ID

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        return

    await message.answer(
        "🛠 *Панель администратора*",
        reply_markup=get_admin_main_menu(),
        parse_mode="MarkdownV2"
    )

@router.callback_query(F.data == "admin_main")
async def admin_main(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await state.clear()
    await callback.message.edit_text(
        "🛠 *Панель администратора*",
        reply_markup=get_admin_main_menu(),
        parse_mode="MarkdownV2"
    )

@router.callback_query(F.data == "admin_services")
async def admin_services(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    async for session in get_db_session():
        services = await get_active_services(session)
        text = "Текущие услуги:\n\n"
        for s in services:
            text += f"- {s.name} ({s.price}₽, {s.duration_minutes}мин)\n"

        await callback.message.edit_text(
            text,
            reply_markup=get_admin_services_menu()
        )

@router.callback_query(F.data == "admin_add_service")
async def admin_add_service_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Введите название новой услуги:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminServiceState.adding_service_name)

@router.message(AdminServiceState.adding_service_name)
async def admin_add_service_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание услуги:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminServiceState.adding_service_desc)

@router.message(AdminServiceState.adding_service_desc)
async def admin_add_service_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Введите цену услуги (целое число):", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminServiceState.adding_service_price)

@router.message(AdminServiceState.adding_service_price)
async def admin_add_service_price(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите целое число.")
        return
    await state.update_data(price=int(message.text))
    await message.answer("Введите длительность услуги в минутах:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminServiceState.adding_service_duration)

@router.message(AdminServiceState.adding_service_duration)
async def admin_add_service_duration(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите целое число.")
        return

    data = await state.get_data()
    async for session in get_db_session():
        await add_service(
            session,
            name=data["name"],
            description=data["description"],
            price=data["price"],
            duration_minutes=int(message.text)
        )
        await message.answer("Услуга успешно добавлена!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data == "admin_edit_services")
async def admin_edit_services_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    async for session in get_db_session():
        services = await get_all_services(session)
        if not services:
            await callback.message.edit_text("Список услуг пуст.", reply_markup=get_admin_services_menu())
            return
        await callback.message.edit_text(
            "Выберите услугу для редактирования:",
            reply_markup=get_admin_edit_services_menu(services)
        )

@router.callback_query(F.data.startswith("admin_edit_service_"))
async def admin_edit_service_details(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    service_id = int(callback.data.split("_")[3])
    async for session in get_db_session():
        service = await get_service(session, service_id)
        if not service:
            await callback.message.edit_text("Услуга не найдена.", reply_markup=get_admin_services_menu())
            return

        status = "Активна" if service.is_active else "Неактивна"
        text = (
            f"🔹 *{escape_md(service.name)}*\n\n"
            f"Описание: {escape_md(service.description or 'Нет')}\n"
            f"Цена: {service.price}₽\n"
            f"Длительность: {service.duration_minutes} мин\n"
            f"Статус: {status}"
        )

        await callback.message.edit_text(
            text,
            reply_markup=get_admin_edit_service_options(service.id, service.is_active),
            parse_mode="MarkdownV2"
        )

@router.callback_query(F.data.startswith("admin_editsvc_toggle_"))
async def admin_editsvc_toggle(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    service_id = int(callback.data.split("_")[3])
    async for session in get_db_session():
        service = await get_service(session, service_id)
        if service:
            new_status = not service.is_active
            await update_service(session, service_id, is_active=new_status)
            status_msg = "активирована" if new_status else "деактивирована"
            await callback.answer(f"Услуга {status_msg}", show_alert=True)
            # Re-call the details menu
            await admin_edit_service_details(callback, state)

@router.callback_query(F.data.startswith("admin_editsvc_name_"))
async def admin_editsvc_name_start(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[3])
    await state.update_data(service_id=service_id)
    await callback.message.edit_text("Введите новое название:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminEditServiceState.editing_service_name)

@router.message(AdminEditServiceState.editing_service_name)
async def admin_editsvc_name_save(message: Message, state: FSMContext):
    data = await state.get_data()
    async for session in get_db_session():
        await update_service(session, data["service_id"], name=message.text)
    await message.answer("Название обновлено!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data.startswith("admin_editsvc_desc_"))
async def admin_editsvc_desc_start(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[3])
    await state.update_data(service_id=service_id)
    await callback.message.edit_text("Введите новое описание:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminEditServiceState.editing_service_desc)

@router.message(AdminEditServiceState.editing_service_desc)
async def admin_editsvc_desc_save(message: Message, state: FSMContext):
    data = await state.get_data()
    async for session in get_db_session():
        await update_service(session, data["service_id"], description=message.text)
    await message.answer("Описание обновлено!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data.startswith("admin_editsvc_price_"))
async def admin_editsvc_price_start(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[3])
    await state.update_data(service_id=service_id)
    await callback.message.edit_text("Введите новую цену (целое число):", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminEditServiceState.editing_service_price)

@router.message(AdminEditServiceState.editing_service_price)
async def admin_editsvc_price_save(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите целое число.")
        return
    data = await state.get_data()
    async for session in get_db_session():
        await update_service(session, data["service_id"], price=int(message.text))
    await message.answer("Цена обновлена!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data.startswith("admin_editsvc_dur_"))
async def admin_editsvc_dur_start(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[3])
    await state.update_data(service_id=service_id)
    await callback.message.edit_text("Введите новую длительность в минутах:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminEditServiceState.editing_service_duration)

@router.message(AdminEditServiceState.editing_service_duration)
async def admin_editsvc_dur_save(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите целое число.")
        return
    data = await state.get_data()
    async for session in get_db_session():
        await update_service(session, data["service_id"], duration_minutes=int(message.text))
    await message.answer("Длительность обновлена!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data == "admin_schedule")
async def admin_schedule(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    async for session in get_db_session():
        schedule = await get_schedule(session)

        days_str = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        text = "📅 *График работы:*\n\n"
        for s in schedule:
            day_name = days_str[s.day_of_week]
            if s.is_working_day:
                text += f"✅ {day_name}: {s.start_time} - {s.end_time}\n"
            else:
                text += f"❌ {day_name}: Выходной\n"

        text += "\nВыберите день недели для редактирования:"
        await callback.message.edit_text(text, reply_markup=get_admin_schedule_days(), parse_mode="MarkdownV2")

@router.callback_query(F.data.startswith("admin_sched_day_"))
async def admin_sched_day(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    day_of_week = int(callback.data.split("_")[3])
    await state.update_data(day_of_week=day_of_week)

    days_str = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    day_name = days_str[day_of_week]

    await callback.message.edit_text(
        f"Редактирование: *{day_name}*\n\nУстановите статус дня:",
        reply_markup=get_admin_schedule_is_working(),
        parse_mode="MarkdownV2"
    )
    await state.set_state(AdminScheduleState.setting_is_working)

@router.callback_query(AdminScheduleState.setting_is_working, F.data.startswith("admin_sched_work_"))
async def admin_sched_work(callback: CallbackQuery, state: FSMContext):
    is_working = callback.data.split("_")[3] == "1"
    await state.update_data(is_working=is_working)

    if not is_working:
        data = await state.get_data()
        async for session in get_db_session():
            await update_schedule(session, data["day_of_week"], False, "00:00", "00:00")
        await callback.message.edit_text("✅ День установлен как выходной.", reply_markup=get_admin_main_menu())
        await state.clear()
    else:
        await callback.message.edit_text(
            "Введите часы работы в формате HH:MM-HH:MM (например: 09:00-18:00):",
            reply_markup=get_cancel_admin_action()
        )
        await state.set_state(AdminScheduleState.setting_hours)

@router.message(AdminScheduleState.setting_hours)
async def admin_sched_hours(message: Message, state: FSMContext):
    import re
    if not re.match(r"^\d{2}:\d{2}-\d{2}:\d{2}$", message.text):
        await message.answer("Неверный формат. Пожалуйста, используйте HH:MM-HH:MM (например, 09:00-18:00).")
        return

    start_time, end_time = message.text.split("-")
    data = await state.get_data()

    async for session in get_db_session():
        await update_schedule(session, data["day_of_week"], True, start_time, end_time)

    await message.answer("✅ График работы обновлен!", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data == "admin_appointments")
async def admin_appointments(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    async for session in get_db_session():
        appts = await get_all_active_appointments(session)
        if not appts:
            await callback.message.edit_text("Актуальных записей нет.", reply_markup=get_admin_main_menu())
            return

        text = "🗓 *Актуальные записи:*\n\n"
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()

        for a in appts:
            date_str = escape_md(a.appointment_date.strftime("%d.%m %H:%M"))
            text += f"ID: {a.id} \\| {date_str} \\- {escape_md(a.service.name)} \\({escape_md(a.user.name)}\\)\n"
            builder.row(InlineKeyboardButton(text=f"❌ Отменить запись #{a.id}", callback_data=f"admin_cancel_appt_{a.id}"))

        builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="admin_main"))

        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="MarkdownV2")

@router.callback_query(F.data.startswith("admin_cancel_appt_"))
async def admin_cancel_appt(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    appt_id = int(callback.data.split("_")[3])
    async for session in get_db_session():
        appts = await get_all_active_appointments(session)
        target_appt = next((a for a in appts if a.id == appt_id), None)

        if target_appt:
            await cancel_appointment(session, appt_id)
            user_id = target_appt.user.telegram_id
            service_name = target_appt.service.name
            date_str = target_appt.appointment_date.strftime("%d.%m.%Y %H:%M")

            # Notify user
            try:
                await callback.bot.send_message(
                    user_id,
                    f"⚠️ Ваша запись на услугу *{escape_md(service_name)}* \\({escape_md(date_str)}\\) была отменена администратором\\.",
                    parse_mode="MarkdownV2"
                )
            except Exception:
                pass

            await callback.message.answer(f"Запись #{appt_id} отменена.")
            await admin_appointments(callback) # Refresh list

@router.callback_query(F.data == "admin_crm")
async def admin_crm(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    async for session in get_db_session():
        users = await get_all_users(session)
        if not users:
            await callback.message.edit_text("Список клиентов пуст.", reply_markup=get_admin_main_menu())
            return

        await callback.message.edit_text(
            "👥 Выберите клиента для просмотра истории:",
            reply_markup=get_admin_crm_users(users)
        )

@router.callback_query(F.data.startswith("admin_crm_user_"))
async def admin_crm_user_history(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    telegram_id = int(callback.data.split("_")[3])

    async for session in get_db_session():
        user = await get_user_by_telegram_id(session, telegram_id)
        if not user:
            await callback.message.edit_text("Клиент не найден.", reply_markup=get_admin_main_menu())
            return

        appts = await get_user_appointments(session, telegram_id)

        text = f"👤 *История записей клиента: {escape_md(user.name)}*\n\n"

        if not appts:
            text += "Нет записей."
        else:
            for a in appts:
                status = "✅ Актуально" if a.status == "active" else "❌ Отменено" if a.status == "cancelled" else "🏁 Завершено"
                date_str = a.appointment_date.strftime("%d\\.%m\\.%Y %H:%M")
                text += f"▫️ {escape_md(a.service.name)} — {date_str} \\[{status}\\]\n"

        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 К списку клиентов", callback_data="admin_crm")]])

        await callback.message.edit_text(text, reply_markup=kb, parse_mode="MarkdownV2")

@router.callback_query(F.data == "admin_mass_mail")
async def admin_mass_mail_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Введите текст для массовой рассылки всем клиентам:", reply_markup=get_cancel_admin_action())
    await state.set_state(AdminMailingState.writing_message)

@router.message(AdminMailingState.writing_message)
async def admin_mass_mail_send(message: Message, state: FSMContext):
    async for session in get_db_session():
        users = await get_all_users(session)
        count = 0
        for u in users:
            if u.telegram_id == config.ADMIN_ID: continue
            try:
                await message.bot.send_message(u.telegram_id, message.text)
                count += 1
            except Exception:
                pass

        await message.answer(f"✅ Рассылка завершена. Отправлено: {count} сообщений.", reply_markup=get_admin_main_menu())
    await state.clear()

@router.callback_query(F.data == "admin_cancel_action")
async def admin_cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Действие отменено.", reply_markup=get_admin_main_menu())

# Handle admin replying to a forwarded message from a client
@router.message(F.reply_to_message)
async def admin_reply_to_client(message: Message):
    if not is_admin(message.from_user.id):
        return

    original_text = message.reply_to_message.text
    if original_text and "Новое сообщение от клиента" in original_text:
        try:
            # Extract Telegram ID from the message format: "... [ID: 12345]: ..."
            start_idx = original_text.find("[ID: ") + 5
            end_idx = original_text.find("]", start_idx)
            if start_idx > 4 and end_idx > start_idx:
                client_id = int(original_text[start_idx:end_idx])

                # Send reply to client
                await message.bot.send_message(
                    client_id,
                    f"📨 *Ответ от мастера:*\n\n{escape_md(message.text)}",
                    parse_mode="MarkdownV2"
                )
                await message.reply("Ответ успешно отправлен клиенту.")
        except Exception as e:
            await message.reply(f"Ошибка при отправке ответа: {e}")
