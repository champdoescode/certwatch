"""SQL and column names for project persistence."""

from certwatch.db.schema.tables.projects import PROJECTS_TABLE

PROJECT_COLUMNS = "id, name, owner_id"
INSERT_PROJECT = (
    f"INSERT INTO {PROJECTS_TABLE} (name, owner_id) "
    f"VALUES (%s, %s) RETURNING {PROJECT_COLUMNS}"
)
SELECT_PROJECTS = (
    f"SELECT {PROJECT_COLUMNS} FROM {PROJECTS_TABLE} ORDER BY name, id"
)
SELECT_PROJECTS_FOR_OWNER = (
    f"SELECT {PROJECT_COLUMNS} FROM {PROJECTS_TABLE} "
    f"WHERE owner_id = %s ORDER BY name, id"
)
SELECT_PROJECT_BY_ID = (
    f"SELECT {PROJECT_COLUMNS} FROM {PROJECTS_TABLE} WHERE id = %s"
)
SELECT_PROJECT_NAME_FOR_OWNER = (
    f"SELECT 1 FROM {PROJECTS_TABLE} WHERE owner_id = %s AND name = %s"
)

COLUMN_ID = "id"
COLUMN_NAME = "name"
COLUMN_OWNER_ID = "owner_id"
