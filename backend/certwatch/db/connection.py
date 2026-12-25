"""PostgreSQL connection boundary."""

from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import quote

import psycopg

from certwatch.config.settings import Settings
from certwatch.db.connection_sql import (
    DATABASE_NAME_COLUMN,
    DATABASE_USER_COLUMN,
    PING_NO_ROW_MESSAGE,
    PING_QUERY,
    URI_SAFE_CHARACTERS,
)
from certwatch.db.session import (
    DatabaseRow,
    DatabaseSession,
    MissingDatabaseRowError,
    open_psycopg_connection,
)
from certwatch.errors import CertWatchError


class DatabaseConnectionError(CertWatchError):
    """Raised when the application cannot connect to PostgreSQL."""


def build_connection_uri(settings: Settings) -> str:
    user = quote(settings.db_user, safe=URI_SAFE_CHARACTERS)
    password = quote(settings.db_password, safe=URI_SAFE_CHARACTERS)
    database_name = quote(settings.db_name, safe=URI_SAFE_CHARACTERS)
    return (
        f"postgresql://{user}:{password}"
        f"@{settings.db_host}:{settings.db_port}/{database_name}"
    )


@contextmanager
def open_connection(settings: Settings) -> Iterator[DatabaseSession]:
    connection = _connect(settings)
    session = DatabaseSession(connection)
    try:
        yield session
    finally:
        session.close()


@contextmanager
def open_transaction(settings: Settings) -> Iterator[DatabaseSession]:
    session = DatabaseSession(_connect(settings))
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def ping_database(settings: Settings) -> str:
    try:
        return _ping_connected_database(settings)
    except MissingDatabaseRowError as error:
        raise DatabaseConnectionError(PING_NO_ROW_MESSAGE) from error


def _ping_connected_database(settings: Settings) -> str:
    with open_connection(settings) as session:
        return _connected_as(session.require_one(PING_QUERY))


def _connect(settings: Settings) -> psycopg.Connection:
    try:
        return open_psycopg_connection(build_connection_uri(settings))
    except psycopg.Error as error:
        raise DatabaseConnectionError(
            f"Could not connect to PostgreSQL database "
            f"'{settings.db_name}' on {settings.db_host}:{settings.db_port}. "
            f"Check that the database exists and .env credentials are correct."
        ) from error


def _connected_as(row: DatabaseRow) -> str:
    database_name = row.text(DATABASE_NAME_COLUMN)
    database_user = row.text(DATABASE_USER_COLUMN)
    return f"{database_name} as {database_user}"
