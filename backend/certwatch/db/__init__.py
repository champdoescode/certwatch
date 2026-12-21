"""Database connection and schema bootstrap."""

from certwatch.db.connection import (
    DatabaseConnectionError,
    open_connection,
    ping_database,
)
from certwatch.db.schema import SchemaInitializationError, initialize_schema

__all__ = [
    "DatabaseConnectionError",
    "SchemaInitializationError",
    "initialize_schema",
    "open_connection",
    "ping_database",
]
