"""Load validated settings from environment variables and the project .env."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Environment variables override .env values, which override defaults."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
        str_strip_whitespace=True,
        hide_input_in_errors=True,
    )

    app_name: str = Field(default="AI Data Analyst Agent", min_length=1)
    app_env: Literal["development", "testing", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    db_host: str = Field(default="localhost", min_length=1)
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: str = Field(default="ai_data_analyst", pattern=r"^[a-z][a-z0-9_]*$")
    db_user: str = Field(default="ai_analyst_dev", min_length=1)
    # Optional at startup; database utilities require a real password explicitly.
    db_password: SecretStr | None = None


def load_settings() -> Settings:
    """Read settings on demand; importing this module has no startup effects."""
    return Settings()
