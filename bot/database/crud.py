from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from bot.database.models import User, Service, Appointment, AIContext, Schedule
from datetime import datetime, timedelta

async def get_or_create_user(session: AsyncSession, telegram_id: int, name: str, is_admin: bool = False) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        user = User(telegram_id=telegram_id, name=name, is_admin=is_admin)
        session.add(user)
        await session.commit()
        await session.refresh(user)

        # Create empty AI context for new user
        context = AIContext(user_id=user.id, history=[])
        session.add(context)
        await session.commit()

    return user

async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def get_all_users(session: AsyncSession) -> list[User]:
    stmt = select(User)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_active_services(session: AsyncSession) -> list[Service]:
    stmt = select(Service).where(Service.is_active == True)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_all_services(session: AsyncSession) -> list[Service]:
    stmt = select(Service)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def update_service_status(session: AsyncSession, service_id: int, is_active: bool) -> bool:
    stmt = update(Service).where(Service.id == service_id).values(is_active=is_active)
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0

async def delete_service(session: AsyncSession, service_id: int) -> bool:
    stmt = delete(Service).where(Service.id == service_id)
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0

async def add_service(session: AsyncSession, name: str, description: str, price: int, duration_minutes: int) -> Service:
    service = Service(name=name, description=description, price=price, duration_minutes=duration_minutes)
    session.add(service)
    await session.commit()
    await session.refresh(service)
    return service

async def update_service(session: AsyncSession, service_id: int, name: str, description: str, price: int, duration_minutes: int) -> bool:
    stmt = update(Service).where(Service.id == service_id).values(
        name=name,
        description=description,
        price=price,
        duration_minutes=duration_minutes
    )
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0

async def get_service(session: AsyncSession, service_id: int) -> Service:
    stmt = select(Service).where(Service.id == service_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def create_appointment(session: AsyncSession, telegram_id: int, service_id: int, appointment_date: datetime) -> Appointment:
    user = await get_user_by_telegram_id(session, telegram_id)
    appointment = Appointment(
        user_id=user.id,
        service_id=service_id,
        appointment_date=appointment_date,
        status="active"
    )
    session.add(appointment)
    await session.commit()
    await session.refresh(appointment)
    return appointment

async def get_user_appointments(session: AsyncSession, telegram_id: int) -> list[Appointment]:
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user: return []

    stmt = select(Appointment).where(Appointment.user_id == user.id).options(selectinload(Appointment.service))
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_all_active_appointments(session: AsyncSession) -> list[Appointment]:
    stmt = select(Appointment).where(Appointment.status == "active").options(selectinload(Appointment.service), selectinload(Appointment.user))
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_all_user_appointments_admin(session: AsyncSession, user_id: int) -> list[Appointment]:
    stmt = select(Appointment).where(Appointment.user_id == user_id).options(selectinload(Appointment.service), selectinload(Appointment.user))
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_user_by_id(session: AsyncSession, user_id: int) -> User:
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def cancel_appointment(session: AsyncSession, appointment_id: int) -> bool:
    stmt = update(Appointment).where(Appointment.id == appointment_id).values(status="cancelled")
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0

async def mark_reminder_sent(session: AsyncSession, appointment_id: int, reminder_type: str):
    if reminder_type == "24h":
        stmt = update(Appointment).where(Appointment.id == appointment_id).values(reminder_24h_sent=True)
    elif reminder_type == "2h":
        stmt = update(Appointment).where(Appointment.id == appointment_id).values(reminder_2h_sent=True)
    else:
        return
    await session.execute(stmt)
    await session.commit()

async def get_schedule(session: AsyncSession) -> list[Schedule]:
    stmt = select(Schedule).order_by(Schedule.day_of_week)
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_schedule_for_day(session: AsyncSession, day_of_week: int) -> Schedule:
    stmt = select(Schedule).where(Schedule.day_of_week == day_of_week)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def update_schedule(session: AsyncSession, day_of_week: int, is_working: bool, start_time: str, end_time: str):
    stmt = update(Schedule).where(Schedule.day_of_week == day_of_week).values(
        is_working_day=is_working,
        start_time=start_time,
        end_time=end_time
    )
    await session.execute(stmt)
    await session.commit()

async def get_ai_context(session: AsyncSession, telegram_id: int) -> list[dict]:
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user: return []

    stmt = select(AIContext).where(AIContext.user_id == user.id)
    result = await session.execute(stmt)
    context = result.scalar_one_or_none()
    return context.history if context else []

async def update_ai_context(session: AsyncSession, telegram_id: int, new_messages: list[dict]):
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user: return

    stmt = select(AIContext).where(AIContext.user_id == user.id)
    result = await session.execute(stmt)
    context = result.scalar_one_or_none()

    if context:
        # Keep only the last 15 messages (plus system prompt, which is handled in service)
        updated_history = (context.history + new_messages)[-15:]
        context.history = updated_history
        await session.commit()
