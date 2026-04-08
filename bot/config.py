from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
from pydantic import Field, BeforeValidator
from typing_extensions import Annotated

def parse_int_list(v: str | list) -> list[int]:
    if isinstance(v, str):
        return [int(x.strip()) for x in v.split(",") if x.strip()]
    return v

class Settings(BaseSettings):
    bot_token: str
    admin_ids: Annotated[List[int], BeforeValidator(parse_int_list)]
    database_url: str = "sqlite+aiosqlite:///bot.db"
    openrouter_api_key: str
    ai_model: str = "openai/gpt-3.5-turbo"
    timezone: str = "Europe/Moscow"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

config = Settings()
