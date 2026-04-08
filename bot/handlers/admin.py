import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import config
from bot.database.models import User, Service, Appointment
from bot.database.db import AsyncSessionLocal
from datetime import datetime, timedelta
from sqlalchemy import and_

from bot.keyboards.admin_kb import admin_menu_kb, admin_services_kb, admin_edit_service_kb, admin_schedule_kb, admin_apt_details_kb, admin_crm_kb, admin_user_history_kb
from bot.utils.text import escape_md

logger = logging.getLogger(__name__)

router = Router()

import re

class AdminState(StatesGroup):
    add_service_name = State()
    add_service_desc = State()
    add_service_price = State()
    add_service_duration = State()
    edit_service_price = State()
    broadcast_message = State()
    reply_to_client = State()

def is_admin_filter(user_id: int) -> bool:
    return user_id in config.admin_ids

# Use middleware or filter in real app, here we just check manually in MVP
@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin_filter(message.from_user.id):
        return
    await state.clear()
    await message.answer("🔧 *Панель администратора*", reply_markup=admin_menu_kb())

@router.callback_query(F.data == "admin_menu")
async def cb_admin_menu(callback: CallbackQuery, state: FSMContext):
    if not is_admin_filter(callback.from_user.id):
        return
    await state.clear()
    await callback.message.edit_text("🔧 *Панель администратора*", reply_markup=admin_menu_kb())

# --- Services Management ---
@router.callback_query(F.data == "admin_services")
async def cb_admin_services(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Service))
        services = result.scalars().all()

    await callback.message.edit_text("Управление услугами:", reply_markup=admin_services_kb(services))

@router.callback_query(F.data == "admin_add_service")
async def cb_admin_add_service(callback: CallbackQuery, state: FSMContext):
    if not is_admin_filter(callback.from_user.id):
        return
    await state.set_state(AdminState.add_service_name)
    await callback.message.edit_text("Введите название новой услуги:")

@router.message(AdminState.add_service_name)
async def process_add_service_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AdminState.add_service_desc)
    await message.answer("Введите описание услуги (или отправьте '-' для пропуска):")

@router.message(AdminState.add_service_desc)
async def process_add_service_desc(message: Message, state: FSMContext):
    desc = None if message.text == "-" else message.text
    await state.update_data(description=desc)
    await state.set_state(AdminState.add_service_price)
    await message.answer("Введите цену услуги (число):")

@router.message(AdminState.add_service_price)
async def process_add_service_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
    except ValueError:
        await message.answer("Пожалуйста, введите корректное число.")
        return

    await state.update_data(price=price)
    await state.set_state(AdminState.add_service_duration)
    await message.answer("Введите длительность услуги в минутах (число):")

@router.message(AdminState.add_service_duration)
async def process_add_service_duration(message: Message, state: FSMContext):
    try:
        duration = int(message.text)
    except ValueError:
        await message.answer("Пожалуйста, введите целое число.")
        return

    data = await state.get_data()

    async with AsyncSessionLocal() as session:
        service = Service(
            name=data["name"],
            description=data["description"],
            price=data["price"],
            duration_minutes=duration,
            is_active=True
        )
        session.add(service)
        await session.commit()

    await state.clear()
    await message.answer(f"✅ Услуга '{escape_md(data['name'])}' добавлена!", reply_markup=admin_menu_kb())

@router.callback_query(F.data.startswith("admin_edit_service_"))
async def cb_admin_edit_service(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    service_id = int(callback.data.split("_")[3])

    async with AsyncSessionLocal() as session:
        service = await session.get(Service, service_id)

    status_str = "Активна" if service.is_active else "Скрыта"
    text = (
        f"Услуга: {escape_md(service.name)}\n"
        f"Цена: {escape_md(str(service.price))}₽\n"
        f"Статус: {status_str}"
    )

    await callback.message.edit_text(text, reply_markup=admin_edit_service_kb(service_id))

@router.callback_query(F.data.startswith("admin_set_price_"))
async def cb_admin_set_price(callback: CallbackQuery, state: FSMContext):
    if not is_admin_filter(callback.from_user.id):
        return

    service_id = int(callback.data.split("_")[3])
    await state.update_data(edit_service_id=service_id)
    await state.set_state(AdminState.edit_service_price)
    await callback.message.edit_text("Введите новую цену для услуги (число):")

@router.message(AdminState.edit_service_price)
async def process_edit_service_price(message: Message, state: FSMContext):
    try:
        new_price = float(message.text)
    except ValueError:
        await message.answer("Пожалуйста, введите корректное число.")
        return

    data = await state.get_data()
    service_id = data["edit_service_id"]

    async with AsyncSessionLocal() as session:
        service = await session.get(Service, service_id)
        if service:
            service.price = new_price
            await session.commit()

    await state.clear()
    await message.answer("✅ Цена успешно обновлена!", reply_markup=admin_menu_kb())

@router.callback_query(F.data.startswith("admin_toggle_service_"))
async def cb_admin_toggle_service(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    service_id = int(callback.data.split("_")[3])

    async with AsyncSessionLocal() as session:
        service = await session.get(Service, service_id)
        service.is_active = not service.is_active
        await session.commit()

        # refresh list
        result = await session.execute(select(Service))
        services = result.scalars().all()

    await callback.message.edit_text("Управление услугами:", reply_markup=admin_services_kb(services))

# --- Broadcast ---
@router.callback_query(F.data == "admin_broadcast")
async def cb_admin_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin_filter(callback.from_user.id):
        return
    await state.set_state(AdminState.broadcast_message)
    await callback.message.edit_text("Введите сообщение для рассылки всем клиентам:")

@router.message(AdminState.broadcast_message)
async def process_broadcast(message: Message, state: FSMContext, bot: Bot):
    await state.clear()

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.is_admin == False))
        users = result.scalars().all()

    success = 0
    for user in users:
        try:
            await bot.send_message(user.id, f"📢 Сообщение от мастера:\n\n{message.text}")
            success += 1
        except Exception:
            pass

    await message.answer(f"Рассылка завершена. Доставлено: {success}/{len(users)}", reply_markup=admin_menu_kb())

# --- Schedule ---
@router.callback_query(F.data.startswith("admin_schedule_"))
async def cb_admin_schedule(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    period = callback.data.split("_")[2] # 'today' or 'week'
    now = datetime.now()

    if period == "today":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        header = "Расписание на сегодня:"
    else:
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=7)
        header = "Расписание на неделю:"

    async with AsyncSessionLocal() as session:
        stmt = select(Appointment, Service, User).join(Service).join(User).where(
            and_(
                Appointment.status == "active",
                Appointment.datetime_start >= start_date,
                Appointment.datetime_start < end_date
            )
        ).order_by(Appointment.datetime_start)

        result = await session.execute(stmt)
        appointments = result.all()

    if not appointments:
        await callback.message.edit_text(f"{header}\n\nЗаписей нет.", reply_markup=admin_menu_kb())
        return

    await callback.message.edit_text(header, reply_markup=admin_schedule_kb(appointments))

@router.callback_query(F.data.startswith("admin_apt_details_"))
async def cb_admin_apt_details(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    apt_id = int(callback.data.split("_")[3])

    async with AsyncSessionLocal() as session:
        stmt = select(Appointment, Service, User).join(Service).join(User).where(Appointment.id == apt_id)
        result = await session.execute(stmt)
        row = result.first()

        if not row:
            await callback.message.edit_text("Запись не найдена.", reply_markup=admin_menu_kb())
            return

        apt, srv, usr = row

    text = (
        f"📝 *Детали записи*\n\n"
        f"Клиент: {escape_md(usr.full_name)} (@{escape_md(usr.username or 'без_юзернейма')})\n"
        f"Телефон: {escape_md(usr.phone or 'Не указан')}\n"
        f"Услуга: {escape_md(srv.name)}\n"
        f"Дата и время: {escape_md(apt.datetime_start.strftime('%d.%m.%Y %H:%M'))}\n"
        f"Статус: {escape_md(apt.status)}"
    )

    await callback.message.edit_text(text, reply_markup=admin_apt_details_kb(apt_id))

@router.callback_query(F.data.startswith("admin_cancel_apt_"))
async def cb_admin_cancel_apt(callback: CallbackQuery, bot: Bot):
    if not is_admin_filter(callback.from_user.id):
        return

    apt_id = int(callback.data.split("_")[3])

    async with AsyncSessionLocal() as session:
        apt = await session.get(Appointment, apt_id)
        if not apt:
            await callback.answer("Запись не найдена")
            return

        apt.status = "cancelled"
        usr = await session.get(User, apt.user_id)
        srv = await session.get(Service, apt.service_id)
        await session.commit()

    # Notify client
    client_msg = (
        f"❗️ Уважаемый клиент, ваша запись на услугу *{escape_md(srv.name)}* "
        f"на {escape_md(apt.datetime_start.strftime('%d.%m.%Y %H:%M'))} была отменена мастером\\."
    )
    try:
        await bot.send_message(usr.id, client_msg)
    except Exception as e:
        logger.error(f"Failed to notify client {usr.id} about cancellation: {e}")

    await callback.message.edit_text("✅ Запись отменена. Клиент уведомлен.", reply_markup=admin_menu_kb())

# --- Admin Reply to Client ---
@router.message(F.reply_to_message)
async def process_admin_reply(message: Message, bot: Bot):
    if not is_admin_filter(message.from_user.id):
        return

    original_msg = message.reply_to_message.text
    if not original_msg or "ID:" not in original_msg:
        return

    # Extract ID from text like: 👤 John Doe \(ID: `123456789`\)
    # The text we sent in client.py was:
    # f"👤 {escape_md(message.from_user.full_name)} \\(ID: `{message.from_user.id}`\\)\n\n"
    # But Telegram might strip the raw markdown when we read `text`. Let's use regex on raw text.
    match = re.search(r"ID:\s*`?(\d+)`?", original_msg)
    if not match:
        return

    client_id = int(match.group(1))

    reply_text = f"👨‍🔧 *Ответ от мастера:*\n\n{escape_md(message.text)}"

    try:
        await bot.send_message(client_id, reply_text)
        await message.answer("✅ Ответ отправлен клиенту.")
    except Exception as e:
        logger.error(f"Failed to send reply to client {client_id}: {e}")
        await message.answer("❌ Ошибка отправки ответа. Возможно, клиент заблокировал бота.")


# --- CRM ---
@router.callback_query(F.data == "admin_crm")
async def cb_admin_crm(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    async with AsyncSessionLocal() as session:
        # Get all users who are not admins
        result = await session.execute(select(User).where(User.is_admin == False))
        users = result.scalars().all()

    if not users:
        await callback.message.edit_text("База клиентов пуста.", reply_markup=admin_menu_kb())
        return

    await callback.message.edit_text("👥 Список клиентов:", reply_markup=admin_crm_kb(users))

@router.callback_query(F.data.startswith("admin_user_history_"))
async def cb_admin_user_history(callback: CallbackQuery):
    if not is_admin_filter(callback.from_user.id):
        return

    user_id = int(callback.data.split("_")[3])

    async with AsyncSessionLocal() as session:
        user = await session.get(User, user_id)
        if not user:
            await callback.answer("Клиент не найден")
            return

        stmt = select(Appointment, Service).join(Service).where(Appointment.user_id == user_id).order_by(Appointment.datetime_start.desc())
        result = await session.execute(stmt)
        appointments = result.all()

    text = (
        f"👤 *Клиент: {escape_md(user.full_name)}*\n"
        f"Телефон: {escape_md(user.phone or 'Не указан')}\n"
        f"Регистрация: {escape_md(user.created_at.strftime('%d.%m.%Y'))}\n\n"
        f"🗓 *История записей:*\n"
    )

    if not appointments:
        text += "Записей нет."
    else:
        for apt, srv in appointments[:10]: # Show last 10
            text += (
                f"• {escape_md(apt.datetime_start.strftime('%d.%m.%Y %H:%M'))} - "
                f"{escape_md(srv.name)} ({escape_md(apt.status)})\n"
            )

    await callback.message.edit_text(text, reply_markup=admin_user_history_kb())
