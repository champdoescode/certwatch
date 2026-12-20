"""PostgreSQL connection boundary."""

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg

from certwatch.config.settings import Settings


class DatabaseConnectionError(RuntimeError):
    """Raised when the application cannot connect to PostgreSQL."""


def build_connection_uri(settings: Settings) -> str:
    return (
        f"postgresql://{settings.db_user}:{settings.db_password}"
        f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
    )


@contextmanager
def open_connection(settings: Settings) -> Iterator[psycopg.Connection]:
    """Open a short-lived connection; closes automatically on exit."""
    try:
        connection = psycopg.connect(build_connection_uri(settings))
    except psycopg.Error as error:
        raise DatabaseConnectionError(
            f"Could not connect to PostgreSQL database "
            f"'{settings.db_name}' on {settings.db_host}:{settings.db_port}. "
            f"Check that the database exists and .env credentials are correct."
        ) from error

    try:
        yield connection
    finally:
        connection.close()


def ping_database(settings: Settings) -> str:
    """Verify connectivity and return the connected database name."""
    with open_connection(settings) as connection:
        row = connection.execute(
            "SELECT current_database(), current_user"
        ).fetchone()

    if row is None:
        raise DatabaseConnectionError("Connected, but the ping query returned no row.")

    database_name, database_user = row
    return f"{database_name} as {database_user}"
