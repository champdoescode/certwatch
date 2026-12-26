"""PostgreSQL persistence for login accounts."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.session import (
    DatabaseQueryError,
    MissingDatabaseRowError,
    UniqueConstraintError,
)
from certwatch.domain.account import Account
from certwatch.domain.account_errors import (
    AccountNotFoundError,
    DuplicateAccountEmailError,
)
from certwatch.errors import CertWatchError
from certwatch.repositories.account_mapping import StoredAccount, stored_account_from_row
from certwatch.repositories.account_sql import (
    COLUMN_EMAIL,
    COLUMN_OWNER_ID,
    INSERT_ACCOUNT,
    SELECT_ACCOUNT_BY_EMAIL,
    SELECT_ACCOUNT_BY_ID,
    SELECT_ACCOUNT_EMAIL,
)
from certwatch.repositories.owner_repository import PostgresOwnerRepository


class AccountRepositoryError(CertWatchError):
    """Raised when an account database operation fails."""


class PostgresAccountRepository:
    def __init__(
        self, settings: Settings, owners: PostgresOwnerRepository
    ) -> None:
        self._settings = settings
        self._owners = owners

    def add(
        self,
        email: str,
        password_hash: str,
        role: str,
        owner_id: int | None,
        display_name: str,
    ) -> Account:
        try:
            return self._insert_account(
                email, password_hash, role, owner_id, display_name
            )
        except UniqueConstraintError as error:
            raise DuplicateAccountEmailError(email) from error
        except DatabaseQueryError as error:
            raise AccountRepositoryError(
                f"Could not add account for '{email}'."
            ) from error

    def get_stored_by_email(self, email: str) -> StoredAccount:
        try:
            return self._fetch_stored_by_email(email)
        except DatabaseQueryError as error:
            raise AccountRepositoryError(
                f"Could not load account for '{email}'."
            ) from error

    def get_by_id(self, account_id: int) -> Account:
        try:
            return self._fetch_account(account_id)
        except DatabaseQueryError as error:
            raise AccountRepositoryError(
                f"Could not load account #{account_id}."
            ) from error

    def email_exists(self, email: str) -> bool:
        try:
            return self._email_is_registered(email)
        except DatabaseQueryError as error:
            raise AccountRepositoryError(
                f"Could not check account email '{email}'."
            ) from error

    def _insert_account(
        self,
        email: str,
        password_hash: str,
        role: str,
        owner_id: int | None,
        display_name: str,
    ) -> Account:
        try:
            return self._insert_account_row(
                email, password_hash, role, owner_id, display_name
            )
        except MissingDatabaseRowError as error:
            raise AccountRepositoryError(
                f"Account write for '{email}' returned no row."
            ) from error

    def _insert_account_row(
        self,
        email: str,
        password_hash: str,
        role: str,
        owner_id: int | None,
        display_name: str,
    ) -> Account:
        with open_connection(self._settings) as session:
            row = session.require_one(
                INSERT_ACCOUNT,
                (email, password_hash, role, owner_id, True),
            )
            session.commit()
        return stored_account_from_row(row, display_name).account

    def _fetch_stored_by_email(self, email: str) -> StoredAccount:
        with open_connection(self._settings) as session:
            rows = session.fetch_all(SELECT_ACCOUNT_BY_EMAIL, (email,))
        if not rows:
            raise AccountNotFoundError(email)
        row = rows[0]
        return stored_account_from_row(
            row,
            self._display_name(row.optional_integer(COLUMN_OWNER_ID), email),
        )

    def _fetch_account(self, account_id: int) -> Account:
        try:
            return self._fetch_account_row(account_id)
        except MissingDatabaseRowError as error:
            raise AccountNotFoundError(str(account_id)) from error

    def _fetch_account_row(self, account_id: int) -> Account:
        with open_connection(self._settings) as session:
            row = session.require_one(SELECT_ACCOUNT_BY_ID, (account_id,))
        email = row.text(COLUMN_EMAIL)
        return stored_account_from_row(
            row,
            self._display_name(row.optional_integer(COLUMN_OWNER_ID), email),
        ).account

    def _email_is_registered(self, email: str) -> bool:
        with open_connection(self._settings) as session:
            return session.has_matching_row(SELECT_ACCOUNT_EMAIL, (email,))

    def _display_name(self, owner_id: int | None, email: str) -> str:
        if owner_id is None:
            return email
        return self._owners.get_by_id(owner_id).name
