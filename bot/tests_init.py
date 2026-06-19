import pytest
from bot.database.models import User, Service, Appointment, AIContext
from bot.utils.config import config
from bot.utils.text import escape_md

def test_config():
    assert config.admin_ids_list == [123456789]

def test_escape_md():
    assert escape_md("Hello!") == "Hello\\!"
    assert escape_md("Bold *") == "Bold \\*"

def test_models_import():
    assert User.__tablename__ == "users"
    assert Service.__tablename__ == "services"
    assert Appointment.__tablename__ == "appointments"
    assert AIContext.__tablename__ == "ai_context"
