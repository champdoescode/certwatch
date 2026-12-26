"""Checks for PostgreSQL connection URI encoding."""

from certwatch.config.settings import Settings
from certwatch.config.settings_keys import (
    DEFAULT_ADMIN_NAME,
    DEFAULT_DB_PORT,
    DEFAULT_DUE_SOON_DAYS,
    DEFAULT_TOKEN_HOURS,
)
from certwatch.db.connection import build_connection_uri


def test_connection_uri_encodes_password_special_characters() -> None:
    settings = _settings(db_password="p@ss:word/1")

    uri = build_connection_uri(settings)

    assert "p%40ss%3Aword%2F1" in uri
    assert "p@ss:word/1" not in uri


def test_connection_uri_encodes_user_special_characters() -> None:
    settings = _settings(db_user="cert user")

    uri = build_connection_uri(settings)

    assert "cert%20user" in uri


def _settings(
    db_user: str = "cert_user", db_password: str = "secret"
) -> Settings:
    return Settings(
        db_host="localhost",
        db_port=DEFAULT_DB_PORT,
        db_name="certwatch",
        db_user=db_user,
        db_password=db_password,
        due_soon_days=DEFAULT_DUE_SOON_DAYS,
        token_hours=DEFAULT_TOKEN_HOURS,
        admin_name=DEFAULT_ADMIN_NAME,
        admin_email="",
        admin_password="",
    )
