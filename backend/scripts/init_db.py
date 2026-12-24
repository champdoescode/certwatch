"""Create CertWatch tables in the existing PostgreSQL database."""

from certwatch.config import MissingSettingsError, load_settings
from certwatch.db import (
    DatabaseConnectionError,
    SchemaInitializationError,
    initialize_schema,
)

FAILURE_PREFIX = "FAIL: "


def main() -> None:
    try:
        _initialize_database()
    except (
        MissingSettingsError,
        DatabaseConnectionError,
        SchemaInitializationError,
    ) as error:
        print(f"{FAILURE_PREFIX}{error}")
        raise SystemExit(1) from error


def _initialize_database() -> None:
    settings = load_settings()
    initialize_schema(settings)
    print(
        f"OK: tables ready in database '{settings.db_name}' "
        f"on {settings.db_host}:{settings.db_port}"
    )


if __name__ == "__main__":
    main()
