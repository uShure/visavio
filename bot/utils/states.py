from aiogram.fsm.state import State, StatesGroup

class BookingState(StatesGroup):
    choosing_service = State()
    choosing_date = State()
    choosing_time = State()
    confirming = State()

class CommunicationState(StatesGroup):
    writing_to_master = State()
    replying_to_client = State()

class AdminServiceState(StatesGroup):
    adding_service_name = State()
    adding_service_desc = State()
    adding_service_price = State()
    adding_service_duration = State()

class AdminServiceEditState(StatesGroup):
    editing_service_name = State()
    editing_service_desc = State()
    editing_service_price = State()
    editing_service_duration = State()

class AdminMailingState(StatesGroup):
    writing_message = State()

class AdminScheduleState(StatesGroup):
    choosing_day = State()
    setting_is_working = State()
    setting_hours = State()
