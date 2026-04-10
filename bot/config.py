from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    BOT_TOKEN: str = "placeholder_token"
    ADMIN_IDS_STR: str = Field(default="", alias="ADMIN_IDS")
    OPENROUTER_API_KEY: str = "placeholder_key"
    DB_URL: str = Field(default="sqlite+aiosqlite:///data.db", alias="DB_URL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def ADMIN_IDS(self) -> List[int]:
        if not self.ADMIN_IDS_STR:
            return []
        try:
            return [int(id_str.strip()) for id_str in self.ADMIN_IDS_STR.split(",") if id_str.strip()]
        except ValueError:
            return []

config = Settings()
