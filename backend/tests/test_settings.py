"""Sanity checks for environment settings loading."""

import os
from pathlib import Path

import pytest

from certwatch.config.settings import MissingSettingsError, load_settings


def test_load_settings_raises_when_required_keys_are_missing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _clear_certwatch_env(monkeypatch)
    empty_env = tmp_path / ".env"
    empty_env.write_text("", encoding="utf-8")

    with pytest.raises(MissingSettingsError) as error:
        load_settings(empty_env)

    assert "CERTWATCH_DB_HOST" in str(error.value)


def test_load_settings_reads_values_from_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _clear_certwatch_env(monkeypatch)
    monkeypatch.setenv("CERTWATCH_DB_HOST", "db.local")
    monkeypatch.setenv("CERTWATCH_DB_PORT", "5433")
    monkeypatch.setenv("CERTWATCH_DB_NAME", "certwatch_test")
    monkeypatch.setenv("CERTWATCH_DB_USER", "cert_user")
    monkeypatch.setenv("CERTWATCH_DB_PASSWORD", "secret")
    monkeypatch.setenv("CERTWATCH_DUE_SOON_DAYS", "7")

    empty_env = tmp_path / ".env"
    empty_env.write_text("", encoding="utf-8")

    settings = load_settings(empty_env)

    assert settings.db_host == "db.local"
    assert settings.db_port == 5433
    assert settings.db_name == "certwatch_test"
    assert settings.db_user == "cert_user"
    assert settings.db_password == "secret"
    assert settings.due_soon_days == 7


def _clear_certwatch_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.startswith("CERTWATCH_"):
            monkeypatch.delenv(key, raising=False)
