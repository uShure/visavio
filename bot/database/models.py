from sqlalchemy import BigInteger, ForeignKey, JSON, Text, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime
from typing import List, Optional

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    is_admin: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    appointments: Mapped[List["Appointment"]] = relationship(back_populates="user")
    ai_context: Mapped[Optional["AIContext"]] = relationship(back_populates="user", uselist=False)

class Service(Base):
    __tablename__ = 'services'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[int] = mapped_column()
    duration_minutes: Mapped[int] = mapped_column(default=60)
    is_active: Mapped[bool] = mapped_column(default=True)

    appointments: Mapped[List["Appointment"]] = relationship(back_populates="service")

class Appointment(Base):
    __tablename__ = 'appointments'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    service_id: Mapped[int] = mapped_column(ForeignKey('services.id'))
    appointment_date: Mapped[datetime] = mapped_column()
    status: Mapped[str] = mapped_column(String, default="active") # active, completed, cancelled
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    reminder_24h_sent: Mapped[bool] = mapped_column(default=False)
    reminder_2h_sent: Mapped[bool] = mapped_column(default=False)

    user: Mapped["User"] = relationship(back_populates="appointments")
    service: Mapped["Service"] = relationship(back_populates="appointments")

class AIContext(Base):
    __tablename__ = 'ai_context'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), unique=True)
    history: Mapped[list] = mapped_column(JSON, default=list) # List of message dicts {"role": "...", "content": "..."}
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="ai_context")

class Schedule(Base):
    __tablename__ = 'schedule'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    day_of_week: Mapped[int] = mapped_column(unique=True) # 0 = Monday, 6 = Sunday
    is_working_day: Mapped[bool] = mapped_column(default=True)
    start_time: Mapped[str] = mapped_column(String, default="09:00")
    end_time: Mapped[str] = mapped_column(String, default="18:00")
