from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from datetime import datetime, timedelta
from bot.database.db import get_db_session
from bot.database.crud import get_all_active_appointments
from bot.utils.logger import logger
from sqlalchemy.ext.asyncio import AsyncSession

scheduler = AsyncIOScheduler()

async def send_reminders(bot: Bot):
    """Sends reminders for 24h and 2h before the appointment."""
    async for session in get_db_session():
        try:
            appointments = await get_all_active_appointments(session)
            now = datetime.now()

            for appt in appointments:
                user_tg_id = appt.user.telegram_id
                service_name = appt.service.name
                appt_time = appt.appointment_date

                time_diff = appt_time - now

                from bot.utils.text import escape_md
                escaped_service_name = escape_md(service_name)
                escaped_time = escape_md(appt_time.strftime('%H:%M'))

                # Check 24 hours reminder (strictly between 23-24h)
                if not appt.reminder_24h_sent and timedelta(hours=23) <= time_diff <= timedelta(hours=24):
                    msg = f"🔔 Напоминание\\! Вы записаны на услугу *{escaped_service_name}* завтра в {escaped_time}\\."
                    try:
                        await bot.send_message(user_tg_id, msg, parse_mode="MarkdownV2")
                        appt.reminder_24h_sent = True
                        await session.commit()
                    except Exception as e:
                        logger.error(f"Failed to send 24h reminder to {user_tg_id}: {e}")

                # Check 2 hours reminder (strictly between 1-2h)
                elif not appt.reminder_2h_sent and timedelta(hours=1) <= time_diff <= timedelta(hours=2):
                    msg = f"⏰ Скоро визит\\! Ждем Вас на услугу *{escaped_service_name}* сегодня в {escaped_time}\\."
                    try:
                        await bot.send_message(user_tg_id, msg, parse_mode="MarkdownV2")
                        appt.reminder_2h_sent = True
                        await session.commit()
                    except Exception as e:
                        logger.error(f"Failed to send 2h reminder to {user_tg_id}: {e}")
        except Exception as e:
            logger.error(f"Error checking reminders: {e}")

def setup_scheduler(bot: Bot):
    scheduler.add_job(send_reminders, 'cron', minute='*/10', args=[bot])
    scheduler.start()
    logger.info("Scheduler started.")
