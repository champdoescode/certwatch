"""SQL and column names for asset persistence."""

from certwatch.db.schema.tables.assets import ASSETS_TABLE

ASSET_COLUMNS = (
    "id, name, asset_type, environment, expiry_date, "
    "owner_id, project_id, service_name, notes, status"
)
INSERT_ASSET = (
    f"INSERT INTO {ASSETS_TABLE} ("
    f"name, asset_type, environment, expiry_date, "
    f"owner_id, project_id, service_name, notes, status"
    f") VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) "
    f"RETURNING {ASSET_COLUMNS}"
)
SELECT_ASSETS = f"SELECT {ASSET_COLUMNS} FROM {ASSETS_TABLE} ORDER BY name, id"
SELECT_ASSET_BY_ID = f"SELECT {ASSET_COLUMNS} FROM {ASSETS_TABLE} WHERE id = %s"
UPDATE_ASSET = (
    f"UPDATE {ASSETS_TABLE} SET "
    f"name = %s, asset_type = %s, environment = %s, expiry_date = %s, "
    f"owner_id = %s, project_id = %s, service_name = %s, notes = %s "
    f"WHERE id = %s "
    f"RETURNING {ASSET_COLUMNS}"
)
UPDATE_ASSET_EXPIRY = (
    f"UPDATE {ASSETS_TABLE} SET expiry_date = %s "
    f"WHERE id = %s "
    f"RETURNING {ASSET_COLUMNS}"
)
UPDATE_ASSET_OWNER = (
    f"UPDATE {ASSETS_TABLE} SET owner_id = %s "
    f"WHERE id = %s "
    f"RETURNING {ASSET_COLUMNS}"
)

COLUMN_ID = "id"
COLUMN_NAME = "name"
COLUMN_ASSET_TYPE = "asset_type"
COLUMN_ENVIRONMENT = "environment"
COLUMN_EXPIRY_DATE = "expiry_date"
COLUMN_OWNER_ID = "owner_id"
COLUMN_PROJECT_ID = "project_id"
COLUMN_SERVICE_NAME = "service_name"
COLUMN_NOTES = "notes"
COLUMN_STATUS = "status"
