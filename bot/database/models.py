from sqlalchemy import Column, Integer, BigInteger, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.ext.mutable import MutableList
from datetime import datetime, timezone

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    # memory specifies using BigInteger for Telegram ID
    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String(100))
    phone = Column(String(20), nullable=True)
    is_admin = Column(Boolean, default=False)
    # timezone-aware datetimes
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    appointments = relationship("Appointment", back_populates="user", cascade="all, delete-orphan")
    ai_context = relationship("AIContext", back_populates="user", uselist=False, cascade="all, delete-orphan")

class Service(Base):
    __tablename__ = 'services'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(Text, nullable=True)
    price = Column(Integer)
    duration_minutes = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)

    appointments = relationship("Appointment", back_populates="service")

class Appointment(Base):
    __tablename__ = 'appointments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.id', ondelete="CASCADE"))
    service_id = Column(Integer, ForeignKey('services.id', ondelete="RESTRICT"))

    # Store aware datetimes
    appointment_date = Column(DateTime(timezone=True))

    status = Column(String(20), default="active")

    # Flags for notification reminders per memory
    reminder_24h_sent = Column(Boolean, default=False)
    reminder_2h_sent = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="appointments")
    service = relationship("Service", back_populates="appointments")

class AIContext(Base):
    __tablename__ = 'ai_context'

    user_id = Column(BigInteger, ForeignKey('users.id', ondelete="CASCADE"), primary_key=True)
    # Using MutableList for JSON to track in-place changes as specified in memory
    history = Column(MutableList.as_mutable(JSON), default=list)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="ai_context")

class Schedule(Base):
    __tablename__ = 'schedule'

    id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(Integer, unique=True) # 0 = Monday, 6 = Sunday
    is_working_day = Column(Boolean, default=True)
    start_time = Column(String, default="09:00")
    end_time = Column(String, default="18:00")
