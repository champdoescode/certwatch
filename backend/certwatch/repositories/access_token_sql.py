"""SQL and column names for access token persistence."""

from certwatch.db.schema.tables.access_tokens import ACCESS_TOKENS_TABLE

TOKEN_COLUMNS = "id, account_id, token_hash, expires_at"
INSERT_ACCESS_TOKEN = (
    f"INSERT INTO {ACCESS_TOKENS_TABLE} (account_id, token_hash, expires_at) "
    f"VALUES (%s, %s, %s) RETURNING {TOKEN_COLUMNS}"
)
SELECT_ACCESS_TOKEN_BY_HASH = (
    f"SELECT {TOKEN_COLUMNS} FROM {ACCESS_TOKENS_TABLE} WHERE token_hash = %s"
)
DELETE_ACCESS_TOKEN_BY_HASH = (
    f"DELETE FROM {ACCESS_TOKENS_TABLE} WHERE token_hash = %s"
)

COLUMN_ID = "id"
COLUMN_ACCOUNT_ID = "account_id"
COLUMN_TOKEN_HASH = "token_hash"
COLUMN_EXPIRES_AT = "expires_at"
