from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from datetime import datetime, timedelta, timezone
from bot.database.db import get_db_session
from bot.database.crud import get_all_active_appointments, mark_reminder_sent
from bot.utils.logger import logger
from bot.utils.text import escape_md

scheduler = AsyncIOScheduler()

async def send_reminders(bot: Bot):
    """Sends reminders for 24h and 2h before the appointment."""
    async for session in get_db_session():
        try:
            appointments = await get_all_active_appointments(session)
            now = datetime.now(timezone.utc)

            for appt in appointments:
                user_tg_id = appt.user.telegram_id
                service_name = escape_md(appt.service.name)
                appt_time_str = escape_md(appt.appointment_date.strftime('%H:%M'))

                # Make sure appointment date is timezone-aware
                appt_time = appt.appointment_date
                if appt_time.tzinfo is None:
                    appt_time = appt_time.replace(tzinfo=timezone.utc)

                time_diff = appt_time - now

                # Skip past appointments
                if time_diff < timedelta(0):
                    continue

                # Check 24 hours reminder (between 23 and 24 hours)
                if timedelta(hours=23) <= time_diff <= timedelta(hours=24) and not appt.reminder_24h_sent:
                    msg = f"🔔 Напоминание\\! Вы записаны на услугу *{service_name}* завтра в {appt_time_str}\\."
                    try:
                        await bot.send_message(user_tg_id, msg, parse_mode="MarkdownV2")
                        await mark_reminder_sent(session, appt.id, "24h")
                    except Exception as e:
                        logger.error(f"Failed to send 24h reminder to {user_tg_id}: {e}")

                # Check 2 hours reminder (between 1 and 2 hours)
                elif timedelta(hours=1) <= time_diff <= timedelta(hours=2) and not appt.reminder_2h_sent:
                    msg = f"⏰ Скоро визит\\! Ждем Вас на услугу *{service_name}* сегодня в {appt_time_str}\\."
                    try:
                        await bot.send_message(user_tg_id, msg, parse_mode="MarkdownV2")
                        await mark_reminder_sent(session, appt.id, "2h")
                    except Exception as e:
                        logger.error(f"Failed to send 2h reminder to {user_tg_id}: {e}")
        except Exception as e:
            logger.error(f"Error checking reminders: {e}")

def setup_scheduler(bot: Bot):
    scheduler.add_job(send_reminders, 'cron', minute='*/10', args=[bot])
    scheduler.start()
    logger.info("Scheduler started.")
