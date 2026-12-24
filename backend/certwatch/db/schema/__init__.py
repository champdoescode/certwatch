"""PostgreSQL table bootstrap for CertWatch metadata."""

from certwatch.db.schema.bootstrap import (
    SCHEMA_STATEMENTS,
    SchemaInitializationError,
    apply_schema,
    initialize_schema,
)
from certwatch.db.schema.tables import (
    ASSETS_TABLE,
    OWNERS_TABLE,
    RENEWALS_TABLE,
    TRACKED_TABLES,
)
from certwatch.db.schema.timestamps import CREATED_AT_COLUMN, UPDATED_AT_COLUMN

__all__ = [
    "ASSETS_TABLE",
    "CREATED_AT_COLUMN",
    "OWNERS_TABLE",
    "RENEWALS_TABLE",
    "SCHEMA_STATEMENTS",
    "SchemaInitializationError",
    "TRACKED_TABLES",
    "UPDATED_AT_COLUMN",
    "apply_schema",
    "initialize_schema",
]
