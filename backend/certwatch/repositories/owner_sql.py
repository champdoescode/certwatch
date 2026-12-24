"""SQL and column names for owner persistence."""

from certwatch.db.schema.tables.owners import OWNERS_TABLE

OWNER_COLUMNS = "id, name, email"
INSERT_OWNER = (
    f"INSERT INTO {OWNERS_TABLE} (name, email) "
    f"VALUES (%s, %s) RETURNING {OWNER_COLUMNS}"
)
SELECT_OWNERS = f"SELECT {OWNER_COLUMNS} FROM {OWNERS_TABLE} ORDER BY name, id"
SELECT_OWNER_EMAIL = f"SELECT 1 FROM {OWNERS_TABLE} WHERE email = %s"
SELECT_OWNER_BY_ID = f"SELECT {OWNER_COLUMNS} FROM {OWNERS_TABLE} WHERE id = %s"

COLUMN_ID = "id"
COLUMN_NAME = "name"
COLUMN_EMAIL = "email"
