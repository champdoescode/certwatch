"""Create CertWatch tables in the existing PostgreSQL database."""

from certwatch.config import load_settings
from certwatch.db import (
    DatabaseConnectionError,
    SchemaInitializationError,
    initialize_schema,
)


def main() -> None:
    settings = load_settings()
    try:
        initialize_schema(settings)
    except (DatabaseConnectionError, SchemaInitializationError) as error:
        print(f"FAIL: {error}")
        raise SystemExit(1) from error

    print(
        f"OK: tables ready in database '{settings.db_name}' "
        f"on {settings.db_host}:{settings.db_port}"
    )


if __name__ == "__main__":
    main()
