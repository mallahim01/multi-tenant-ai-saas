from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SHARED_ENV = PROJECT_ROOT.parent / ".env"

load_dotenv(SHARED_ENV)
load_dotenv(PROJECT_ROOT / ".env", override=True)


class Settings(BaseSettings):
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    admin_api_key: str = Field(default="dev-admin-key", alias="ADMIN_API_KEY")
    database_url: str = Field(default="sqlite:///./app.db", alias="DATABASE_URL")

    model_config = SettingsConfigDict(extra="ignore", populate_by_name=True)


settings = Settings()
