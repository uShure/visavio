from bot.config import config
from bot.database.models import User, Service, Appointment, AIContext, Schedule

def test_config():
    assert isinstance(config.admin_ids_list, list)
    assert len(config.admin_ids_list) > 0
    assert config.admin_ids_list == [123456789, -987654321]

def test_models():
    assert User.__tablename__ == 'users'
    assert Service.__tablename__ == 'services'
    assert Appointment.__tablename__ == 'appointments'
    assert AIContext.__tablename__ == 'ai_context'
    assert Schedule.__tablename__ == 'schedule'