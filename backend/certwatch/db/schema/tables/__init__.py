"""Per-table schema statements, in foreign-key order."""

from certwatch.db.schema.tables.assets import ASSETS_TABLE, assets_schema_statements
from certwatch.db.schema.tables.owners import OWNERS_TABLE, owners_schema_statements
from certwatch.db.schema.tables.renewals import (
    RENEWALS_TABLE,
    renewals_schema_statements,
)

TRACKED_TABLES = (OWNERS_TABLE, ASSETS_TABLE, RENEWALS_TABLE)


def table_schema_statements() -> tuple[str, ...]:
    return (
        *owners_schema_statements(),
        *assets_schema_statements(),
        *renewals_schema_statements(),
    )


__all__ = [
    "ASSETS_TABLE",
    "OWNERS_TABLE",
    "RENEWALS_TABLE",
    "TRACKED_TABLES",
    "table_schema_statements",
]
