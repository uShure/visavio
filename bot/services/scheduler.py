import logging
from datetime import datetime, timedelta
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import Appointment, User, Service
from bot.database.db import AsyncSessionLocal
from aiogram import Bot
from bot.utils.text import escape_md

logger = logging.getLogger(__name__)

async def notify_admin_booking_changed(bot: Bot, admin_ids: list[int], appointment: Appointment, action: str):
    """
    Instantly notifies all admins when a booking is created or cancelled.
    action: "created" | "cancelled"
    """
    action_text = "Новая запись" if action == "created" else "Запись отменена клиентом"

    # Needs async session to load relationships if they aren't eager loaded
    async with AsyncSessionLocal() as session:
        # Re-fetch appointment with relationships
        stmt = select(Appointment).where(Appointment.id == appointment.id)
        result = await session.execute(stmt)
        apt = result.scalar_one_or_none()
        if not apt:
            return

        # load user and service
        user = await session.get(User, apt.user_id)
        service = await session.get(Service, apt.service_id)

        msg = (
            f"🔔 *{escape_md(action_text)}*\n\n"
            f"👤 Клиент: {escape_md(user.full_name)} {escape_md(user.username if user.username else '')}\n"
            f"📞 Телефон: {escape_md(user.phone or 'Не указан')}\n"
            f"💇‍♀️ Услуга: {escape_md(service.name)}\n"
            f"🗓 Дата: {escape_md(apt.datetime_start.strftime('%d.%m.%Y %H:%M'))}"
        )

        for admin_id in admin_ids:
            try:
                await bot.send_message(chat_id=admin_id, text=msg)
            except Exception as e:
                logger.error(f"Failed to send admin notification to {admin_id}: {e}")


async def check_reminders(bot: Bot):
    """
    Scheduled job to check for upcoming appointments and send reminders.
    Sends reminders at exactly 24h and 2h before the appointment.
    """
    now = datetime.now()

    # 24h reminder window: appointments starting in between 23h and 24h
    window_24h_start = now + timedelta(hours=23)
    window_24h_end = now + timedelta(hours=24)

    # 2h reminder window: appointments starting in between 1h and 2h
    window_2h_start = now + timedelta(hours=1)
    window_2h_end = now + timedelta(hours=2)

    async with AsyncSessionLocal() as session:
        # Check 24h reminders
        stmt_24h = select(Appointment).where(
            and_(
                Appointment.status == "active",
                Appointment.reminder_24h_sent == False,
                Appointment.datetime_start >= window_24h_start,
                Appointment.datetime_start <= window_24h_end
            )
        )
        result_24h = await session.execute(stmt_24h)
        for apt in result_24h.scalars():
            await send_reminder(bot, session, apt, "24 часа")
            apt.reminder_24h_sent = True

        # Check 2h reminders
        stmt_2h = select(Appointment).where(
            and_(
                Appointment.status == "active",
                Appointment.reminder_2h_sent == False,
                Appointment.datetime_start >= window_2h_start,
                Appointment.datetime_start <= window_2h_end
            )
        )
        result_2h = await session.execute(stmt_2h)
        for apt in result_2h.scalars():
            await send_reminder(bot, session, apt, "2 часа")
            apt.reminder_2h_sent = True

        await session.commit()

async def send_reminder(bot: Bot, session: AsyncSession, appointment: Appointment, time_left: str):
    """Helper to send the actual reminder message to the client."""
    user = await session.get(User, appointment.user_id)
    service = await session.get(Service, appointment.service_id)

    msg = (
        f"⏳ *Напоминание о записи*\n\n"
        f"Здравствуйте, {escape_md(user.full_name)}\\!\n"
        f"Напоминаем, что через {escape_md(time_left)} у вас запись:\n"
        f"💇‍♀️ Услуга: {escape_md(service.name)}\n"
        f"🗓 Время: {escape_md(appointment.datetime_start.strftime('%d.%m.%Y %H:%M'))}\n\n"
        f"Ждем вас\\!"
    )
    try:
        await bot.send_message(chat_id=user.id, text=msg)
    except Exception as e:
        logger.error(f"Failed to send reminder to user {user.id}: {e}")
