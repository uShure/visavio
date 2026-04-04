from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    bot_token: str = Field(alias="BOT_TOKEN")
    openrouter_api_key: str = Field(alias="OPENROUTER_API_KEY")
    admin_ids: str = Field(alias="ADMIN_IDS")
    database_url: str = Field(alias="DATABASE_URL", default="sqlite+aiosqlite:///bot.db")

    @property
    def admin_ids_list(self) -> List[int]:
        return [int(admin_id.strip()) for admin_id in self.admin_ids.split(",") if admin_id.strip().isdigit()]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

config = Settings()
