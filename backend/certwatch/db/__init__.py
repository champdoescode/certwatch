"""Database connection boundary."""

from certwatch.db.connection import (
    DatabaseConnectionError,
    open_connection,
    ping_database,
)

__all__ = ["DatabaseConnectionError", "open_connection", "ping_database"]
