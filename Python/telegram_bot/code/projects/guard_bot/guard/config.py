from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: SecretStr
    database_url: str = "sqlite+aiosqlite:///guard.db"
    warn_limit: int = 3
    flood_limit: int = 5
    flood_period: float = 5.0
