import calendar
from datetime import datetime, timedelta, timezone
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def generate_calendar(year: int = None, month: int = None) -> InlineKeyboardMarkup:
    """Generate simple inline calendar."""
    now = datetime.now(timezone.utc)
    if year is None:
        year = now.year
    if month is None:
        month = now.month

    builder = InlineKeyboardBuilder()

    # Header with Month and Year
    month_names = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
                   "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
    builder.row(InlineKeyboardButton(text=f"{month_names[month-1]} {year}", callback_data="ignore"))

    # Days of week
    days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    builder.row(*[InlineKeyboardButton(text=d, callback_data="ignore") for d in days])

    # Calendar days
    month_calendar = calendar.monthcalendar(year, month)
    for week in month_calendar:
        row = []
        for day in week:
            if day == 0:
                row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
            else:
                date_str = f"{year}-{month:02d}-{day:02d}"
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                if date_obj < now.date():
                    row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
                else:
                    row.append(InlineKeyboardButton(text=str(day), callback_data=f"date_{date_str}"))
        builder.row(*row)

    # Navigation
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    builder.row(
        InlineKeyboardButton(text="◀️", callback_data=f"cal_{prev_year}_{prev_month}"),
        InlineKeyboardButton(text="Отмена", callback_data="cancel_booking"),
        InlineKeyboardButton(text="▶️", callback_data=f"cal_{next_year}_{next_month}")
    )

    return builder.as_markup()

def generate_time_slots(date_str: str, schedule, occupied_intervals: list[tuple[datetime, datetime]], service_duration: int) -> InlineKeyboardMarkup:
    """Generate time slots for a given date based on schedule, occupied intervals and requested service duration."""
    builder = InlineKeyboardBuilder()

    if not schedule.is_working_day:
        builder.row(InlineKeyboardButton(text="В этот день мастер не работает", callback_data="ignore"))
        builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_calendar"))
        return builder.as_markup()

    start_time = datetime.strptime(schedule.start_time, "%H:%M")
    end_time = datetime.strptime(schedule.end_time, "%H:%M")

    current = start_time
    slots = []
    now = datetime.now(timezone.utc)
    target_date = datetime.strptime(date_str, "%Y-%m-%d").date()

    while current < end_time:
        slot_end = current + timedelta(minutes=service_duration)
        time_str = current.strftime("%H:%M")

        # Convert current time and slot_end to full datetime objects for easy comparison
        current_dt = datetime.combine(target_date, current.time()).replace(tzinfo=timezone.utc)
        slot_end_dt = datetime.combine(target_date, slot_end.time()).replace(tzinfo=timezone.utc)
        end_dt = datetime.combine(target_date, end_time.time()).replace(tzinfo=timezone.utc)

        # Ensure the entire slot fits within the working hours
        if slot_end_dt > end_dt:
             current += timedelta(minutes=30)
             continue

        # Don't show slots in the past for today
        if target_date == now.date() and current_dt <= now:
            current += timedelta(minutes=30)
            continue

        # Check if this slot overlaps with any occupied interval
        is_occupied = False
        for occ_start, occ_end in occupied_intervals:
            # Ensure occupied intervals are timezone aware
            if occ_start.tzinfo is None:
                occ_start = occ_start.replace(tzinfo=timezone.utc)
            if occ_end.tzinfo is None:
                occ_end = occ_end.replace(tzinfo=timezone.utc)

            if current_dt < occ_end and slot_end_dt > occ_start:
                is_occupied = True
                break

        if not is_occupied:
            slots.append(InlineKeyboardButton(text=time_str, callback_data=f"time_{time_str}"))

        # We step by 30 mins to offer more flexibility
        current += timedelta(minutes=30)

    if not slots:
        builder.row(InlineKeyboardButton(text="Нет свободного времени", callback_data="ignore"))
    else:
        # Pack slots into 3 columns
        builder.row(*slots, width=3)

    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data=f"back_to_calendar"))

    return builder.as_markup()
