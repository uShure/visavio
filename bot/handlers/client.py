from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.crud import get_or_create_user, get_active_services, get_user_appointments, get_service, update_ai_context, get_ai_context, cancel_appointment
from bot.database.db import get_db_session
from bot.keyboards.client_kb import get_main_menu, get_services_list
from bot.services.ai import get_ai_response
from bot.utils.states import CommunicationState
from bot.config import config

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    async for session in get_db_session():
        is_admin = message.from_user.id in config.admin_ids_list
        await get_or_create_user(session, message.from_user.id, message.from_user.full_name, is_admin)

    await message.answer(
        "👋 Добро пожаловать! Я ваш виртуальный помощник.\n\n"
        "Чем я могу помочь вам сегодня?",
        reply_markup=get_main_menu()
    )

@router.callback_query(F.data == "back_to_main")
async def process_back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "👋 Главное меню. Чем я могу помочь?",
        reply_markup=get_main_menu()
    )

@router.callback_query(F.data == "view_services")
async def view_services(callback: CallbackQuery):
    async for session in get_db_session():
        services = await get_active_services(session)
        if not services:
            await callback.message.edit_text("К сожалению, список услуг пока пуст.", reply_markup=get_main_menu())
            return

        await callback.message.edit_text(
            "💇‍♀️ *Наши услуги и цены:*\n\nВыберите услугу для подробной информации:",
            reply_markup=get_services_list(services),
            parse_mode="MarkdownV2"
        )

@router.callback_query(F.data.startswith("info_service_"))
async def service_info(callback: CallbackQuery):
    service_id = int(callback.data.split("_")[2])
    async for session in get_db_session():
        service = await get_service(session, service_id)
        if service:
            from bot.utils.text import escape_md
            name = escape_md(service.name)
            desc = escape_md(service.description) if service.description else ""
            price = escape_md(str(service.price))
            duration = escape_md(str(service.duration_minutes))
            text = f"🔹 *{name}*\n\n"
            if desc:
                text += f"Описание: {desc}\n"
            text += f"💵 Цена: {price}₽\n"
            text += f"⏱ Длительность: {duration} мин\n"

            # Reusing the get_services_list logic by just adding a back button.
            # In a real app we might want a specific keyboard here.
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 К списку услуг", callback_data="view_services")]])
            await callback.message.edit_text(text, reply_markup=kb, parse_mode="MarkdownV2")

@router.callback_query(F.data == "my_appointments")
async def my_appointments(callback: CallbackQuery):
    async for session in get_db_session():
        appts = await get_user_appointments(session, callback.from_user.id)

        if not appts:
            await callback.message.edit_text("У вас пока нет записей.", reply_markup=get_main_menu())
            return

        from bot.utils.text import escape_md
        text = "👤 *Ваши записи:*\n\n"
        for a in appts:
            status = "✅ Актуально" if a.status == "active" else "❌ Отменено" if a.status == "cancelled" else "🏁 Завершено"
            date_str = escape_md(a.appointment_datetime.strftime("%d.%m.%Y %H:%M"))
            service_name = escape_md(a.service.name)
            status_esc = escape_md(status)
            text += f"▫️ {service_name} — {date_str} \\[{status_esc}\\]\n"

        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()
        for a in appts:
            if a.status == "active":
                builder.row(InlineKeyboardButton(text=f"❌ Отменить запись на {a.service.name} ({a.appointment_datetime.strftime('%d.%m %H:%M')})", callback_data=f"client_cancel_appt_{a.id}"))
        builder.row(InlineKeyboardButton(text="🔙 В главное меню", callback_data="back_to_main"))

        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="MarkdownV2")

@router.callback_query(F.data.startswith("client_cancel_appt_"))
async def process_client_cancel_appt(callback: CallbackQuery):
    appt_id = int(callback.data.split("_")[3])
    async for session in get_db_session():
        # First verify it belongs to user
        appts = await get_user_appointments(session, callback.from_user.id)
        target_appt = next((a for a in appts if a.id == appt_id), None)

        if target_appt and target_appt.status == "active":
            from bot.utils.text import escape_md
            from bot.utils.logger import logger
            await cancel_appointment(session, appt_id)

            # Notify admins
            full_name = escape_md(callback.from_user.full_name)
            username = escape_md(callback.from_user.username or "")
            service_name = escape_md(target_appt.service.name)
            date_str = escape_md(target_appt.appointment_datetime.strftime('%d.%m.%Y %H:%M'))
            msg_text = (
                f"⚠️ *Отмена записи клиентом\\!*\n\n"
                f"👤 Клиент: {full_name} \\(@{username}\\)\n"
                f"🔹 Услуга: {service_name}\n"
                f"🗓 Дата и время: {date_str}"
            )
            for admin_id in config.admin_ids_list:
                try:
                    await callback.bot.send_message(
                        admin_id,
                        msg_text,
                        parse_mode="MarkdownV2"
                    )
                except Exception as e:
                    logger.error(f"Failed to send cancellation notification to admin {admin_id}: {e}")

            await callback.answer("Запись отменена", show_alert=True)
            await my_appointments(callback)
        else:
            await callback.answer("Запись не найдена или уже отменена.", show_alert=True)

@router.callback_query(F.data == "contact_master")
async def contact_master(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Напишите ваше сообщение, и я передам его мастеру.",
        reply_markup=None
    )
    await state.set_state(CommunicationState.writing_to_master)

@router.message(CommunicationState.writing_to_master)
async def process_master_message(message: Message, state: FSMContext):
    # Forward to admins
    from bot.utils.logger import logger
    msg_text = (
        f"📩 Новое сообщение от клиента {message.from_user.full_name} (@{message.from_user.username}) [ID: {message.from_user.id}]:\n\n{message.text}\n\n"
        f"Чтобы ответить, сделайте Reply (ответить) на это сообщение."
    )
    for admin_id in config.admin_ids_list:
        try:
            await message.bot.send_message(admin_id, msg_text)
        except Exception as e:
            logger.error(f"Failed to forward message to admin {admin_id}: {e}")

    await message.answer("Ваше сообщение передано мастеру! Мы ответим вам в ближайшее время.", reply_markup=get_main_menu())
    await state.clear()

@router.callback_query(F.data == "ask_ai")
async def ask_ai(callback: CallbackQuery):
    await callback.message.edit_text(
        "🤖 Привет! Я виртуальный администратор. Задайте мне любой вопрос об услугах, ценах или записи."
    )

@router.message(F.text & ~F.text.startswith('/'))
async def process_ai_chat(message: Message, state: FSMContext):
    # Ignore if user is in any state (booking, etc)
    current_state = await state.get_state()
    if current_state:
        return

    async for session in get_db_session():
        # Get active services for context
        services = await get_active_services(session)
        services_context = "\n".join([f"- {s.name}: {s.price} руб, {s.duration_minutes} мин. {s.description or ''}" for s in services])

        history = await get_ai_context(session, message.from_user.id)

        # We send a "typing" action
        await message.bot.send_chat_action(message.chat.id, action="typing")

        response = await get_ai_response(history, message.text, services_context)

        # Update context
        new_messages = [
            {"role": "user", "content": message.text},
            {"role": "assistant", "content": response}
        ]
        await update_ai_context(session, message.from_user.id, new_messages)

        await message.answer(response, parse_mode=None)
