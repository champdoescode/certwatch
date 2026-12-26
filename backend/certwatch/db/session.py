"""PostgreSQL session boundary that hides psycopg types."""

from datetime import datetime
from typing import Protocol

import psycopg
from psycopg.rows import dict_row

from certwatch.errors import CertWatchError


class DatabaseQueryError(CertWatchError):
    """Raised when a PostgreSQL statement fails."""


class UniqueConstraintError(DatabaseQueryError):
    """Raised when a unique constraint rejects a write."""


class ForeignKeyConstraintError(DatabaseQueryError):
    """Raised when a foreign key constraint rejects a write."""


class MissingDatabaseRowError(DatabaseQueryError):
    """Raised when a statement that must return a row returns none."""


class DatabaseRow:
    def __init__(self, values: dict[str, object]) -> None:
        self._values = values

    def integer(self, column: str) -> int:
        return int(self._values[column])

    def text(self, column: str) -> str:
        return str(self._values[column])

    def optional_text(self, column: str) -> str:
        value = self._values[column]
        if value is None:
            return ""
        return str(value)

    def optional_integer(self, column: str) -> int | None:
        value = self._values[column]
        if value is None:
            return None
        return int(value)

    def flag(self, column: str) -> bool:
        return bool(self._values[column])

    def moment(self, column: str) -> datetime:
        value = self._values[column]
        if isinstance(value, datetime):
            return value
        return datetime.fromisoformat(str(value))


class QueryCursor(Protocol):
    def fetchone(self) -> dict[str, object] | None: ...

    def fetchall(self) -> list[dict[str, object]]: ...


class DatabaseSession:
    def __init__(self, connection: psycopg.Connection) -> None:
        self._connection = connection

    def execute(
        self, statement: str, parameters: tuple[object, ...] = ()
    ) -> None:
        self._run(statement, parameters)

    def require_one(
        self, statement: str, parameters: tuple[object, ...] = ()
    ) -> DatabaseRow:
        row = self._run(statement, parameters).fetchone()
        if row is None:
            raise MissingDatabaseRowError("The query returned no row.")
        return DatabaseRow(row)

    def has_matching_row(
        self, statement: str, parameters: tuple[object, ...] = ()
    ) -> bool:
        return self._run(statement, parameters).fetchone() is not None

    def fetch_all(
        self, statement: str, parameters: tuple[object, ...] = ()
    ) -> list[DatabaseRow]:
        return [
            DatabaseRow(row)
            for row in self._run(statement, parameters).fetchall()
        ]

    def commit(self) -> None:
        self._connection.commit()

    def rollback(self) -> None:
        self._connection.rollback()

    def close(self) -> None:
        self._connection.close()

    def _run(self, statement: str, parameters: tuple[object, ...]) -> QueryCursor:
        try:
            return self._connection.execute(statement, parameters)
        except psycopg.errors.UniqueViolation as error:
            raise UniqueConstraintError(str(error)) from error
        except psycopg.errors.ForeignKeyViolation as error:
            raise ForeignKeyConstraintError(str(error)) from error
        except psycopg.Error as error:
            raise DatabaseQueryError(str(error)) from error


def open_psycopg_connection(connection_uri: str) -> psycopg.Connection:
    return psycopg.connect(connection_uri, row_factory=dict_row)
