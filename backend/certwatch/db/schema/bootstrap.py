"""Apply CertWatch table schema to PostgreSQL."""

from typing import Protocol

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.schema.tables import table_schema_statements
from certwatch.db.schema.timestamps import CREATE_SET_UPDATED_AT_FUNCTION
from certwatch.db.session import DatabaseQueryError
from certwatch.errors import CertWatchError

SCHEMA_STATEMENTS = (
    CREATE_SET_UPDATED_AT_FUNCTION,
    *table_schema_statements(),
)


class SchemaInitializationError(CertWatchError):
    """Raised when CertWatch tables cannot be created."""


class SchemaConnection(Protocol):
    def execute(self, statement: str) -> object: ...

    def commit(self) -> None: ...


def initialize_schema(settings: Settings) -> None:
    """Create tables and timestamp columns if they do not exist."""
    try:
        _create_tables(settings)
    except DatabaseQueryError as error:
        raise SchemaInitializationError(
            f"Could not create CertWatch tables in database '{settings.db_name}'."
        ) from error


def apply_schema(connection: SchemaConnection) -> None:
    for statement in SCHEMA_STATEMENTS:
        connection.execute(statement)
    connection.commit()


def _create_tables(settings: Settings) -> None:
    with open_connection(settings) as connection:
        apply_schema(connection)
