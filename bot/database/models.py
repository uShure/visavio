from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

from sqlalchemy import BigInteger

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(BigInteger, unique=True, index=True)
    name = Column(String)
    phone = Column(String, nullable=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    appointments = relationship("Appointment", back_populates="user")
    ai_context = relationship("AI_Context", back_populates="user", uselist=False)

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

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    service_id = Column(Integer, ForeignKey('services.id'))
    appointment_date = Column(DateTime)
    status = Column(String, default="active") # active, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)

    reminder_24h_sent = Column(Boolean, default=False)
    reminder_2h_sent = Column(Boolean, default=False)

    user = relationship("User", back_populates="appointments")
    service = relationship("Service", back_populates="appointments")

class AI_Context(Base):
    __tablename__ = 'ai_context'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True)
    history = Column(JSON, default=list) # List of message dicts {"role": "...", "content": "..."}
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="ai_context")

class Schedule(Base):
    __tablename__ = 'schedule'

    id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(Integer, unique=True, nullable=True) # 0 = Monday, 6 = Sunday
    date = Column(DateTime, unique=True, nullable=True) # Used for specific overrides
    is_working_day = Column(Boolean, default=True)
    start_time = Column(String, default="09:00")
    end_time = Column(String, default="18:00")
