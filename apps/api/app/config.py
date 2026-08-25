from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "WhatsApp Governance Platform"
    app_env: str = "development"
    database_url: str = "sqlite:///./data/whatsapp_governance.db"
    seed_demo_data: bool = True
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:8000"
    whatsapp_profile_dir: str = "playwright/.auth/whatsapp-profile"
    whatsapp_headless: bool = False
    whatsapp_timeout_ms: int = 20_000
    whatsapp_allowlist: str = ""
    whatsapp_blocklist: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
