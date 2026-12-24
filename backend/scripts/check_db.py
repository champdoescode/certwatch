"""Smoke-check: load .env and ping PostgreSQL."""

from certwatch.config import MissingSettingsError, load_settings
from certwatch.db import DatabaseConnectionError, ping_database

FAILURE_PREFIX = "FAIL: "


def main() -> None:
    try:
        _ping_configured_database()
    except (MissingSettingsError, DatabaseConnectionError) as error:
        print(f"{FAILURE_PREFIX}{error}")
        raise SystemExit(1) from error


def _ping_configured_database() -> None:
    settings = load_settings()
    connected_as = ping_database(settings)
    print(
        f"OK: connected to database '{settings.db_name}' "
        f"on {settings.db_host}:{settings.db_port} ({connected_as})"
    )


if __name__ == "__main__":
    main()
