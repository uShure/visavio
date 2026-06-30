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
            from datetime import timezone
            from bot.utils.text import escape_md

            appointments = await get_all_active_appointments(session)
            now = datetime.now(timezone.utc)

            for appt in appointments:
                user_tg_id = appt.user.telegram_id
                service_name_escaped = escape_md(appt.service.name)
                appt_time = appt.appointment_datetime
                # Ensure appt_time is timezone-aware for comparison
                if appt_time.tzinfo is None:
                    appt_time = appt_time.replace(tzinfo=timezone.utc)

                time_diff = appt_time - now
                time_str_escaped = escape_md(appt_time.strftime('%H:%M'))

                # Check 24 hours reminder
                if timedelta(hours=23) <= time_diff <= timedelta(hours=24) and not appt.reminder_24h_sent:
                    msg = f"🔔 Напоминание\\! Вы записаны на услугу *{service_name_escaped}* завтра в {time_str_escaped}\\."
                    try:
                        await bot.send_message(user_tg_id, msg, parse_mode="MarkdownV2")
                        appt.reminder_24h_sent = True
                        await session.commit()
                    except Exception as e:
                        logger.error(f"Failed to send 24h reminder to {user_tg_id}: {e}")

                # Check 2 hours reminder
                elif timedelta(hours=1) <= time_diff <= timedelta(hours=2) and not appt.reminder_2h_sent:
                    msg = f"⏰ Скоро визит\\! Ждем Вас на услугу *{service_name_escaped}* сегодня в {time_str_escaped}\\."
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
