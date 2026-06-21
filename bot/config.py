from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_ID: str
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def admin_ids_list(self) -> List[int]:
        ids = []
        for admin_id_str in self.ADMIN_ID.split(","):
            admin_id_str = admin_id_str.strip()
            if admin_id_str.lstrip("-").isdigit():
                ids.append(int(admin_id_str))
        return ids

config = Settings()
