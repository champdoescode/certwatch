"""SQL and column names for renewal persistence."""

from certwatch.db.schema.tables.renewals import RENEWALS_TABLE

RENEWAL_COLUMNS = (
    "id, asset_id, old_expiry_date, new_expiry_date, renewed_on, note"
)
INSERT_RENEWAL = (
    f"INSERT INTO {RENEWALS_TABLE} ("
    f"asset_id, old_expiry_date, new_expiry_date, renewed_on, note"
    f") VALUES (%s, %s, %s, %s, %s) "
    f"RETURNING {RENEWAL_COLUMNS}"
)
SELECT_RENEWALS_FOR_ASSET = (
    f"SELECT {RENEWAL_COLUMNS} FROM {RENEWALS_TABLE} "
    f"WHERE asset_id = %s ORDER BY id"
)

COLUMN_ID = "id"
COLUMN_ASSET_ID = "asset_id"
COLUMN_OLD_EXPIRY_DATE = "old_expiry_date"
COLUMN_NEW_EXPIRY_DATE = "new_expiry_date"
COLUMN_RENEWED_ON = "renewed_on"
COLUMN_NOTE = "note"
