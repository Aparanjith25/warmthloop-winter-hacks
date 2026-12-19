"""Centralized application settings loaded from environment variables."""

from dataclasses import dataclass, field
from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from backend/.env if present (safe no-op if missing).
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _parse_origins(raw_origins: str) -> list[str]:
    """Parse a comma-separated list of CORS origins."""
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    """Typed container for environment-backed settings.

    No AWS access keys or secrets are stored here. When deployed on AWS,
    credentials will come automatically from the Lambda IAM execution role.
    """

    app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "WarmthLoop API"))
    app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    app_version: str = field(default_factory=lambda: os.getenv("APP_VERSION", "0.1.0"))
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_origins(
            os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        )
    )
    aws_region: str = field(default_factory=lambda: os.getenv("AWS_REGION", "ap-south-1"))
    dynamodb_table_name: str = field(
        default_factory=lambda: os.getenv("DYNAMODB_TABLE_NAME", "warmthloop-items-dev")
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings so environment parsing runs only once."""
    return Settings()
