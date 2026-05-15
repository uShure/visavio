from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.database.crud import get_active_services, get_service, create_appointment, get_schedule_for_day, get_all_active_appointments
from bot.database.db import get_db_session
from bot.keyboards.client_kb import get_services_list, get_confirmation_kb, get_main_menu
from bot.utils.states import BookingState
from bot.utils.calendar import generate_calendar, generate_time_slots
from bot.utils.text import escape_md
from bot.config import config
from datetime import datetime, timedelta, timezone

router = Router()

@router.callback_query(F.data == "book_appointment")
async def start_booking(callback: CallbackQuery, state: FSMContext):
    async for session in get_db_session():
        services = await get_active_services(session)
        if not services:
            await callback.message.edit_text("К сожалению, сейчас нет доступных услуг.", reply_markup=get_main_menu())
            return

        await callback.message.edit_text(
            "💇‍♀️ Выберите услугу для записи:",
            reply_markup=get_services_list(services, booking=True)
        )
        await state.set_state(BookingState.choosing_service)

@router.callback_query(BookingState.choosing_service, F.data.startswith("select_service_"))
async def process_service(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[2])
    await state.update_data(service_id=service_id)

    await callback.message.edit_text(
        "🗓 Выберите дату записи:",
        reply_markup=generate_calendar()
    )
    await state.set_state(BookingState.choosing_date)

@router.callback_query(BookingState.choosing_date, F.data.startswith("cal_"))
async def process_calendar_nav(callback: CallbackQuery):
    _, year, month = callback.data.split("_")
    await callback.message.edit_text(
        "🗓 Выберите дату записи:",
        reply_markup=generate_calendar(int(year), int(month))
    )

@router.callback_query(F.data == "back_to_calendar")
async def back_to_calendar(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🗓 Выберите дату записи:",
        reply_markup=generate_calendar()
    )
    await state.set_state(BookingState.choosing_date)

@router.callback_query(BookingState.choosing_date, F.data.startswith("date_"))
async def process_date(callback: CallbackQuery, state: FSMContext):
    date_str = callback.data.split("_")[1]
    await state.update_data(date=date_str)

    dt_obj = datetime.strptime(date_str, "%Y-%m-%d")
    day_of_week = dt_obj.weekday()

    data = await state.get_data()
    async for session in get_db_session():
        schedule = await get_schedule_for_day(session, day_of_week)
        selected_service = await get_service(session, data["service_id"])

        # Get all appointments for that day to find occupied intervals
        all_appts = await get_all_active_appointments(session)
        occupied_intervals = []
        for a in all_appts:
            appt_date = a.appointment_date
            if appt_date.tzinfo is not None:
                # Compare in local naive for simplicity with the selected naive date or convert dt_obj to UTC
                pass # We will just compare dates

            # Since appointments might be timezone aware, let's normalize to UTC
            appt_date_utc = appt_date
            if appt_date.tzinfo is None:
                appt_date_utc = appt_date.replace(tzinfo=timezone.utc)
            else:
                appt_date_utc = appt_date.astimezone(timezone.utc)

            # We assume dt_obj selected by user is in system's local time, but we just compare day strings
            if appt_date_utc.strftime("%Y-%m-%d") == date_str:
                start_dt = appt_date_utc
                end_dt = start_dt + timedelta(minutes=a.service.duration_minutes)
                occupied_intervals.append((start_dt, end_dt))

        await callback.message.edit_text(
            f"🕒 Вы выбрали: {date_str}\nТеперь выберите время:",
            reply_markup=generate_time_slots(date_str, schedule, occupied_intervals, selected_service.duration_minutes)
        )
        await state.set_state(BookingState.choosing_time)

@router.callback_query(BookingState.choosing_time, F.data.startswith("time_"))
async def process_time(callback: CallbackQuery, state: FSMContext):
    time_str = callback.data.split("_")[1]
    await state.update_data(time=time_str)

    data = await state.get_data()
    async for session in get_db_session():
        service = await get_service(session, data["service_id"])

        name_esc = escape_md(service.name)
        date_esc = escape_md(data['date'])
        time_esc = escape_md(data['time'])
        price_esc = escape_md(service.price)

        text = (
            "📋 *Подтверждение записи*\n\n"
            f"🔹 Услуга: {name_esc}\n"
            f"🗓 Дата: {date_esc}\n"
            f"🕒 Время: {time_esc}\n"
            f"💵 Стоимость: {price_esc}₽\n\n"
            "Все верно?"
        )

        await callback.message.edit_text(
            text,
            reply_markup=get_confirmation_kb(),
            parse_mode="MarkdownV2"
        )
        await state.set_state(BookingState.confirming)

@router.callback_query(BookingState.confirming, F.data == "confirm_booking_yes")
async def process_confirm(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    date_str = f"{data['date']} {data['time']}"
    # Parse as naive and then convert to utc
    dt_obj_naive = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    # For MVP we treat the input as UTC directly
    dt_obj_utc = dt_obj_naive.replace(tzinfo=timezone.utc)

    async for session in get_db_session():
        appt = await create_appointment(
            session,
            telegram_id=callback.from_user.id,
            service_id=data["service_id"],
            appointment_date=dt_obj_utc
        )
        service = await get_service(session, data["service_id"])

        # Notify admin
        full_name_esc = escape_md(callback.from_user.full_name)
        username_esc = escape_md(callback.from_user.username) if callback.from_user.username else ""
        service_name_esc = escape_md(service.name)
        date_esc = escape_md(dt_obj_utc.strftime('%d.%m.%Y %H:%M'))

        for admin_id in config.admin_ids_list:
            try:
                await callback.bot.send_message(
                    int(admin_id),
                    f"🔔 *Новая запись\\!*\n\n"
                    f"👤 Клиент: {full_name_esc} \\(@{username_esc}\\)\n"
                    f"🔹 Услуга: {service_name_esc}\n"
                    f"🗓 Дата и время: {date_esc}",
                    parse_mode="MarkdownV2"
                )
            except Exception:
                pass

        await callback.message.edit_text(
            "✅ Запись успешно оформлена! Ждем вас в назначенное время.",
            reply_markup=get_main_menu()
        )
    await state.clear()

@router.callback_query(BookingState.confirming, F.data == "confirm_booking_no")
async def process_cancel_confirm(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Запись отменена. Возврат в главное меню.",
        reply_markup=get_main_menu()
    )
    await state.clear()

@router.callback_query(F.data == "cancel_booking")
async def process_cancel_booking(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Действие отменено.",
        reply_markup=get_main_menu()
    )
