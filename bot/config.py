from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def admin_ids_list(self) -> list[int]:
        admin_ids = []
        for admin_id in self.ADMIN_IDS.split(","):
            admin_id = admin_id.strip()
            if admin_id and admin_id.lstrip("-").isdigit():
                admin_ids.append(int(admin_id))
        return admin_ids

config = Settings()
