"""SQL and column names for account persistence."""

from certwatch.db.schema.tables.accounts import ACCOUNTS_TABLE

ACCOUNT_COLUMNS = "id, email, password_hash, role, owner_id, is_active"
INSERT_ACCOUNT = (
    f"INSERT INTO {ACCOUNTS_TABLE} "
    f"(email, password_hash, role, owner_id, is_active) "
    f"VALUES (%s, %s, %s, %s, %s) RETURNING {ACCOUNT_COLUMNS}"
)
SELECT_ACCOUNT_BY_EMAIL = (
    f"SELECT {ACCOUNT_COLUMNS} FROM {ACCOUNTS_TABLE} WHERE email = %s"
)
SELECT_ACCOUNT_BY_ID = (
    f"SELECT {ACCOUNT_COLUMNS} FROM {ACCOUNTS_TABLE} WHERE id = %s"
)
SELECT_ACCOUNT_EMAIL = f"SELECT 1 FROM {ACCOUNTS_TABLE} WHERE email = %s"

COLUMN_ID = "id"
COLUMN_EMAIL = "email"
COLUMN_PASSWORD_HASH = "password_hash"
COLUMN_ROLE = "role"
COLUMN_OWNER_ID = "owner_id"
COLUMN_IS_ACTIVE = "is_active"
