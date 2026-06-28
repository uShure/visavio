from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def admin_ids_list(self) -> List[int]:
        ids = self.ADMIN_IDS.replace(" ", "").split(",")
        return [int(x) for x in ids if x.lstrip('-').isdigit()]

config = Settings()
