"""Application settings loaded from environment variables."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

from certwatch.config.settings_keys import (
    DB_HOST_KEY,
    DB_NAME_KEY,
    DB_PASSWORD_KEY,
    DB_PORT_KEY,
    DB_USER_KEY,
    DEFAULT_DB_PORT,
    DEFAULT_DUE_SOON_DAYS,
    DUE_SOON_DAYS_KEY,
    ENV_FILE_NAME,
    MINIMUM_POSITIVE_VALUE,
    REQUIRED_DATABASE_KEYS,
)
from certwatch.errors import CertWatchError


class MissingSettingsError(CertWatchError):
    """Raised when required environment settings are missing."""


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    due_soon_days: int


def load_settings() -> Settings:
    """Load settings from the default .env file and process environment."""
    return _load_settings_from_path(_default_env_file_path())


def load_settings_from(env_file_path: Path) -> Settings:
    """Load settings from a chosen env file and process environment."""
    return _load_settings_from_path(env_file_path)


def _load_settings_from_path(env_file_path: Path) -> Settings:
    load_dotenv(env_file_path)
    _require_database_keys()
    return Settings(
        db_host=os.environ[DB_HOST_KEY],
        db_port=_read_positive_int(DB_PORT_KEY, DEFAULT_DB_PORT),
        db_name=os.environ[DB_NAME_KEY],
        db_user=os.environ[DB_USER_KEY],
        db_password=os.environ[DB_PASSWORD_KEY],
        due_soon_days=_read_positive_int(DUE_SOON_DAYS_KEY, DEFAULT_DUE_SOON_DAYS),
    )


def _default_env_file_path() -> Path:
    project_root = Path(__file__).resolve().parents[2]
    return project_root / ENV_FILE_NAME


def _require_database_keys() -> None:
    missing_keys = [key for key in REQUIRED_DATABASE_KEYS if not os.getenv(key)]
    if missing_keys:
        raise MissingSettingsError(_missing_keys_message(missing_keys))


def _missing_keys_message(missing_keys: list[str]) -> str:
    missing_list = ", ".join(missing_keys)
    return (
        f"Missing required environment variables: {missing_list}. "
        f"Copy .env.example to .env and fill in the values."
    )


def _read_positive_int(key: str, default: int) -> int:
    raw_value = os.getenv(key)
    if raw_value is None or raw_value.strip() == "":
        return default
    return _parse_positive_int(key, raw_value)


def _parse_positive_int(key: str, raw_value: str) -> int:
    try:
        value = int(raw_value)
    except ValueError as error:
        raise MissingSettingsError(
            f"Environment variable {key} must be an integer, got: {raw_value!r}"
        ) from error
    if value < MINIMUM_POSITIVE_VALUE:
        raise MissingSettingsError(
            f"Environment variable {key} must be a positive integer, got: {value}"
        )
    return value
