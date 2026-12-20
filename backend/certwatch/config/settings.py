"""Application settings loaded from environment variables."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_DUE_SOON_DAYS = 14
DEFAULT_DB_PORT = 5432
ENV_FILE_NAME = ".env"

REQUIRED_DATABASE_KEYS = (
    "CERTWATCH_DB_HOST",
    "CERTWATCH_DB_NAME",
    "CERTWATCH_DB_USER",
    "CERTWATCH_DB_PASSWORD",
)


class MissingSettingsError(ValueError):
    """Raised when required environment settings are missing."""


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    due_soon_days: int


def load_settings(env_file_path: Path | None = None) -> Settings:
    """Load settings from .env (if present) and process environment."""
    _load_dotenv_file(env_file_path)
    missing_keys = [key for key in REQUIRED_DATABASE_KEYS if not os.getenv(key)]
    if missing_keys:
        missing_list = ", ".join(missing_keys)
        raise MissingSettingsError(
            f"Missing required environment variables: {missing_list}. "
            f"Copy .env.example to .env and fill in the values."
        )

    return Settings(
        db_host=os.environ["CERTWATCH_DB_HOST"],
        db_port=_read_positive_int("CERTWATCH_DB_PORT", DEFAULT_DB_PORT),
        db_name=os.environ["CERTWATCH_DB_NAME"],
        db_user=os.environ["CERTWATCH_DB_USER"],
        db_password=os.environ["CERTWATCH_DB_PASSWORD"],
        due_soon_days=_read_positive_int(
            "CERTWATCH_DUE_SOON_DAYS", DEFAULT_DUE_SOON_DAYS
        ),
    )


def _load_dotenv_file(env_file_path: Path | None) -> None:
    if env_file_path is not None:
        load_dotenv(env_file_path)
        return

    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ENV_FILE_NAME)


def _read_positive_int(key: str, default: int) -> int:
    raw_value = os.getenv(key)
    if raw_value is None or raw_value.strip() == "":
        return default

    try:
        value = int(raw_value)
    except ValueError as error:
        raise MissingSettingsError(
            f"Environment variable {key} must be an integer, got: {raw_value!r}"
        ) from error

    if value <= 0:
        raise MissingSettingsError(
            f"Environment variable {key} must be a positive integer, got: {value}"
        )

    return value
