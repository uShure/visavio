from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str  # Comma-separated list of admin IDs
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    @property
    def admin_ids_list(self) -> list[int]:
        if not hasattr(self, "_admin_ids_list"):
            self._admin_ids_list = [int(id_str.strip()) for id_str in self.ADMIN_IDS.split(",") if id_str.strip()]
        return self._admin_ids_list

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()
