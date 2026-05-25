from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str  # Comma-separated list of admin IDs
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    @property
    def admin_ids_list(self) -> list[int]:
        ids = []
        for id_str in self.ADMIN_IDS.split(","):
            id_str = id_str.strip()
            if id_str and id_str.lstrip('-').isdigit():
                ids.append(int(id_str))
        return ids

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()
