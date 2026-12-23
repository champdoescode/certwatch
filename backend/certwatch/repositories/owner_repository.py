"""PostgreSQL persistence for owners."""

from typing import Protocol

import psycopg

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.schema.tables.owners import OWNERS_TABLE
from certwatch.domain.errors import DuplicateOwnerEmailError, OwnerNotFoundError
from certwatch.domain.owner import Owner

OWNER_COLUMNS = "id, name, email"


class OwnerStore(Protocol):
    def add(self, name: str, email: str) -> Owner: ...

    def list_all(self) -> list[Owner]: ...

    def email_exists(self, email: str) -> bool: ...


class OwnerRepositoryError(RuntimeError):
    """Raised when an owner database operation fails."""


class PostgresOwnerRepository:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def add(self, name: str, email: str) -> Owner:
        try:
            return self._insert_owner(name, email)
        except psycopg.errors.UniqueViolation as error:
            raise DuplicateOwnerEmailError(email) from error
        except psycopg.Error as error:
            raise OwnerRepositoryError(
                f"Could not add owner with email '{email}'."
            ) from error

    def list_all(self) -> list[Owner]:
        try:
            return self._fetch_owners()
        except psycopg.Error as error:
            raise OwnerRepositoryError("Could not list owners.") from error

    def email_exists(self, email: str) -> bool:
        try:
            return self._email_is_registered(email)
        except psycopg.Error as error:
            raise OwnerRepositoryError(
                f"Could not check owner email '{email}'."
            ) from error

    def get_by_id(self, owner_id: int) -> Owner:
        try:
            return self._fetch_owner(owner_id)
        except psycopg.Error as error:
            raise OwnerRepositoryError(
                f"Could not load owner #{owner_id}."
            ) from error

    def _insert_owner(self, name: str, email: str) -> Owner:
        statement = (
            f"INSERT INTO {OWNERS_TABLE} (name, email) "
            f"VALUES (%s, %s) RETURNING {OWNER_COLUMNS}"
        )
        with open_connection(self._settings) as connection:
            row = connection.execute(statement, (name, email)).fetchone()
            connection.commit()
        if row is None:
            raise OwnerRepositoryError(
                f"Owner write for email '{email}' returned no row."
            )
        return _owner_from_row(row)

    def _fetch_owners(self) -> list[Owner]:
        statement = f"SELECT {OWNER_COLUMNS} FROM {OWNERS_TABLE} ORDER BY name, id"
        with open_connection(self._settings) as connection:
            rows = connection.execute(statement).fetchall()
        return [_owner_from_row(row) for row in rows]

    def _email_is_registered(self, email: str) -> bool:
        statement = f"SELECT 1 FROM {OWNERS_TABLE} WHERE email = %s"
        with open_connection(self._settings) as connection:
            row = connection.execute(statement, (email,)).fetchone()
        return row is not None

    def _fetch_owner(self, owner_id: int) -> Owner:
        statement = f"SELECT {OWNER_COLUMNS} FROM {OWNERS_TABLE} WHERE id = %s"
        with open_connection(self._settings) as connection:
            row = connection.execute(statement, (owner_id,)).fetchone()
        if row is None:
            raise OwnerNotFoundError(owner_id)
        return _owner_from_row(row)


def _owner_from_row(row: tuple[object, ...]) -> Owner:
    owner_id, name, email = row
    return Owner(id=int(owner_id), name=str(name), email=str(email))
