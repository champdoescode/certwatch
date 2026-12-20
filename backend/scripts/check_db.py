"""Smoke-check: load .env and ping PostgreSQL."""

from certwatch.config import load_settings
from certwatch.db import DatabaseConnectionError, ping_database


def main() -> None:
    settings = load_settings()
    try:
        connected_as = ping_database(settings)
    except DatabaseConnectionError as error:
        print(f"FAIL: {error}")
        raise SystemExit(1) from error

    print(
        f"OK: connected to database '{settings.db_name}' "
        f"on {settings.db_host}:{settings.db_port} ({connected_as})"
    )


if __name__ == "__main__":
    main()
