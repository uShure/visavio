import logging
from datetime import datetime, timedelta
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import config
from bot.database.models import User, Service, Appointment
from bot.database.db import AsyncSessionLocal
from bot.keyboards.client_kb import main_menu_kb, cancel_action_kb, ai_chat_kb
from bot.keyboards.booking_kb import booking_services_kb, booking_dates_kb, booking_times_kb, confirm_booking_kb
from bot.services.ai import fetch_ai_response
from bot.services.scheduler import notify_admin_booking_changed
from bot.utils.text import escape_md

logger = logging.getLogger(__name__)

router = Router()

class ClientState(StatesGroup):
    waiting_for_ai_question = State()
    waiting_for_master_message = State()
    booking_select_service = State()
    booking_select_date = State()
    booking_select_time = State()
    booking_confirm = State()

# --- Middleware/Dependency Injection equivalent ---
# For simplicity, we just create a session locally in each handler or use a middleware in production.
# We'll use a decorator-like approach or local instantiation.
async def get_or_create_user(session: AsyncSession, tg_user) -> User:
    user = await session.get(User, tg_user.id)
    if not user:
        is_admin = tg_user.id in config.admin_ids
        user = User(
            id=tg_user.id,
            username=tg_user.username,
            full_name=tg_user.full_name,
            is_admin=is_admin
        )
        session.add(user)
        await session.commit()
    return user

# --- Core Handlers ---

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with AsyncSessionLocal() as session:
        await get_or_create_user(session, message.from_user)

    text = (
        f"Добро пожаловать, {escape_md(message.from_user.full_name)}\\!\n"
        f"Я ваш виртуальный помощник\\. Выберите нужное действие в меню ниже:"
    )
    await message.answer(text, reply_markup=main_menu_kb())

@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    text = f"Главное меню\\. Выберите нужное действие:"
    await callback.message.edit_text(text, reply_markup=main_menu_kb())

@router.callback_query(F.data == "cancel_action")
async def cb_cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    text = f"Действие отменено\\. Выберите нужное действие:"
    await callback.message.edit_text(text, reply_markup=main_menu_kb())

# --- Services List ---
@router.callback_query(F.data == "services_list")
async def cb_services_list(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Service).where(Service.is_active == True))
        services = result.scalars().all()

    if not services:
        await callback.message.edit_text("Услуги пока не добавлены\\.", reply_markup=main_menu_kb())
        return

    text = "💇‍♀️ *Наши услуги и цены:*\n\n"
    for s in services:
        text += f"• *{escape_md(s.name)}* — {escape_md(str(s.price))}₽ \\({s.duration_minutes} мин\\)\n"
        if s.description:
            text += f"_{escape_md(s.description)}_\n"
        text += "\n"

    await callback.message.edit_text(text, reply_markup=ai_chat_kb()) # Back button to main menu

# --- AI Assistant ---
@router.callback_query(F.data == "ask_ai")
async def cb_ask_ai(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ClientState.waiting_for_ai_question)
    text = "🤖 Я готов ответить на ваши вопросы об услугах, ценах и времени работы\\.\n\n_Напишите ваш вопрос в чат:_"
    await callback.message.edit_text(text, reply_markup=cancel_action_kb())

@router.message(ClientState.waiting_for_ai_question)
async def process_ai_message(message: Message, state: FSMContext):
    loading_msg = await message.answer("💬 _Думаю..._")

    async with AsyncSessionLocal() as session:
        # Build context about active services
        result = await session.execute(select(Service).where(Service.is_active == True))
        services = result.scalars().all()
        services_text = "\n".join([f"- {s.name}: {s.price} руб., {s.duration_minutes} мин." for s in services])

        reply = await fetch_ai_response(message.from_user.id, message.text, session, services_text)

    await loading_msg.delete()
    # MarkdownV2 requires escaping, but AI might return unescaped markdown.
    # For MVP, we'll try to escape it using our utility, which might break some AI markdown but prevents errors.
    await message.answer(escape_md(reply), reply_markup=ai_chat_kb())

# --- Contact Master ---
@router.callback_query(F.data == "contact_master")
async def cb_contact_master(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ClientState.waiting_for_master_message)
    text = "📞 Напишите ваше сообщение, и я передам его мастеру\\. Он ответит вам здесь же\\."
    await callback.message.edit_text(text, reply_markup=cancel_action_kb())

@router.message(ClientState.waiting_for_master_message)
async def process_master_message(message: Message, state: FSMContext, bot: Bot):
    if not config.admin_ids:
        await message.answer("К сожалению, сейчас нет доступных мастеров\\.", reply_markup=main_menu_kb())
        await state.clear()
        return

    # Send to first admin (or broadcast to all)
    admin_id = config.admin_ids[0]

    forwarded_text = (
        f"📩 *Новое сообщение от клиента*\n"
        f"👤 {escape_md(message.from_user.full_name)} "
        f"\\(ID: `{message.from_user.id}`\\)\n\n"
        f"{escape_md(message.text)}"
    )

    try:
        await bot.send_message(admin_id, forwarded_text)
        await message.answer("✅ Ваше сообщение передано мастеру\\. Пожалуйста, ожидайте ответа\\.", reply_markup=main_menu_kb())
    except Exception as e:
        logger.error(f"Failed to forward message to admin: {e}")
        await message.answer("❌ Ошибка при отправке сообщения\\.", reply_markup=main_menu_kb())

    await state.clear()

# --- Booking Flow ---
@router.callback_query(F.data == "booking_start")
@router.callback_query(F.data == "book_service_selected_again")
async def cb_booking_start(callback: CallbackQuery, state: FSMContext):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Service).where(Service.is_active == True))
        services = result.scalars().all()

    if not services:
        await callback.message.edit_text("Извините, сейчас нет доступных услуг для записи\\.", reply_markup=main_menu_kb())
        return

    await state.set_state(ClientState.booking_select_service)
    await callback.message.edit_text("Выберите услугу для записи:", reply_markup=booking_services_kb(services))

@router.callback_query(ClientState.booking_select_service, F.data.startswith("book_service_"))
async def cb_booking_service(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[2])
    await state.update_data(service_id=service_id)

    # Generate next 7 days for MVP
    today = datetime.now()
    dates = [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, 8)]

    await state.set_state(ClientState.booking_select_date)
    await callback.message.edit_text("Выберите дату:", reply_markup=booking_dates_kb(dates))

@router.callback_query(ClientState.booking_select_date, F.data.startswith("book_date_"))
async def cb_booking_date(callback: CallbackQuery, state: FSMContext):
    date_str = callback.data.split("_")[2]
    await state.update_data(date_str=date_str)

    # Dummy available times for MVP
    # In a real app, this should calculate from Schedule and existing Appointments
    times = ["10:00", "12:00", "14:00", "16:00"]

    await state.set_state(ClientState.booking_select_time)
    await callback.message.edit_text(f"Выберите время на {date_str}:", reply_markup=booking_times_kb(times, date_str))

@router.callback_query(ClientState.booking_select_time, F.data.startswith("book_time_"))
async def cb_booking_time(callback: CallbackQuery, state: FSMContext):
    time_str = callback.data.split("_")[2]
    await state.update_data(time_str=time_str)

    data = await state.get_data()
    date_str = data["date_str"]
    service_id = data["service_id"]

    async with AsyncSessionLocal() as session:
        service = await session.get(Service, service_id)

    text = (
        f"📝 *Подтверждение записи*\n\n"
        f"Услуга: {escape_md(service.name)}\n"
        f"Дата: {escape_md(date_str)}\n"
        f"Время: {escape_md(time_str)}\n"
        f"Цена: {escape_md(str(service.price))}₽\n\n"
        f"Всё верно?"
    )

    await state.set_state(ClientState.booking_confirm)
    await callback.message.edit_text(text, reply_markup=confirm_booking_kb())

@router.callback_query(ClientState.booking_confirm, F.data == "book_confirm")
async def cb_booking_confirm(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    service_id = data["service_id"]
    date_str = data["date_str"]
    time_str = data["time_str"]

    dt_start = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

    async with AsyncSessionLocal() as session:
        service = await session.get(Service, service_id)
        dt_end = dt_start + timedelta(minutes=service.duration_minutes)

        apt = Appointment(
            user_id=callback.from_user.id,
            service_id=service_id,
            datetime_start=dt_start,
            datetime_end=dt_end,
            status="active"
        )
        session.add(apt)
        await session.commit()
        await session.refresh(apt)

        # Notify admins
        await notify_admin_booking_changed(bot, config.admin_ids, apt, "created")

    await callback.message.edit_text("✅ *Запись успешно подтверждена\\!*\nЖдем вас\\.", reply_markup=main_menu_kb())
    await state.clear()

# --- My Appointments ---
@router.callback_query(F.data == "my_appointments")
async def cb_my_appointments(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        stmt = select(Appointment, Service).join(Service).where(
            Appointment.user_id == callback.from_user.id,
            Appointment.status == "active"
        ).order_by(Appointment.datetime_start)

        result = await session.execute(stmt)
        appointments = result.all()

    if not appointments:
        await callback.message.edit_text("У вас нет активных записей\\.", reply_markup=main_menu_kb())
        return

    text = "🗓 *Ваши предстоящие записи:*\n\n"
    for apt, srv in appointments:
        text += f"• *{escape_md(srv.name)}*\n"
        text += f"  Дата: {escape_md(apt.datetime_start.strftime('%d.%m.%Y %H:%M'))}\n\n"

    await callback.message.edit_text(text, reply_markup=ai_chat_kb())
