from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///bot.db"

    @property
    def admin_ids_list(self) -> List[int]:
        ids = []
        for x in self.ADMIN_IDS.split(','):
            x = x.strip()
            if x and x.lstrip('-').isdigit():
                ids.append(int(x))
        return ids

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()
