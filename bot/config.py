from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str  # Kept as string to support multiple admins, will parse dynamically
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    @property
    def admin_ids_list(self) -> list[str]:
        # Split the string by commas, strip spaces, and validate digits
        # lstrip('-') is used to allow negative IDs (e.g. for Telegram channels/groups)
        return [admin_id.strip() for admin_id in self.ADMIN_IDS.split(",") if admin_id.strip().lstrip('-').isdigit()]

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()
