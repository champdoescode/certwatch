"""Map account rows and stored password hashes."""

from dataclasses import dataclass

from certwatch.db.session import DatabaseRow
from certwatch.domain.account import Account
from certwatch.repositories.account_sql import (
    COLUMN_EMAIL,
    COLUMN_ID,
    COLUMN_IS_ACTIVE,
    COLUMN_OWNER_ID,
    COLUMN_PASSWORD_HASH,
    COLUMN_ROLE,
)


@dataclass(frozen=True)
class StoredAccount:
    account: Account
    password_hash: str


def stored_account_from_row(row: DatabaseRow, display_name: str) -> StoredAccount:
    return StoredAccount(
        account=account_from_row(row, display_name),
        password_hash=row.text(COLUMN_PASSWORD_HASH),
    )


def account_from_row(row: DatabaseRow, display_name: str) -> Account:
    return Account(
        id=row.integer(COLUMN_ID),
        email=row.text(COLUMN_EMAIL),
        role=row.text(COLUMN_ROLE),
        owner_id=row.optional_integer(COLUMN_OWNER_ID),
        is_active=row.flag(COLUMN_IS_ACTIVE),
        display_name=display_name,
    )
