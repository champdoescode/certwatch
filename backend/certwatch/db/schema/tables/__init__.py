"""Per-table schema statements, in foreign-key order."""

from certwatch.db.schema.tables.access_tokens import (
    ACCESS_TOKENS_TABLE,
    access_tokens_schema_statements,
)
from certwatch.db.schema.tables.accounts import ACCOUNTS_TABLE, accounts_schema_statements
from certwatch.db.schema.tables.assets import ASSETS_TABLE, assets_schema_statements
from certwatch.db.schema.tables.owners import OWNERS_TABLE, owners_schema_statements
from certwatch.db.schema.tables.projects import PROJECTS_TABLE, projects_schema_statements
from certwatch.db.schema.tables.renewals import (
    RENEWALS_TABLE,
    renewals_schema_statements,
)

TRACKED_TABLES = (
    OWNERS_TABLE,
    PROJECTS_TABLE,
    ACCOUNTS_TABLE,
    ACCESS_TOKENS_TABLE,
    ASSETS_TABLE,
    RENEWALS_TABLE,
)


def table_schema_statements() -> tuple[str, ...]:
    return (
        *owners_schema_statements(),
        *projects_schema_statements(),
        *accounts_schema_statements(),
        *access_tokens_schema_statements(),
        *assets_schema_statements(),
        *renewals_schema_statements(),
    )


__all__ = [
    "ACCESS_TOKENS_TABLE",
    "ACCOUNTS_TABLE",
    "ASSETS_TABLE",
    "OWNERS_TABLE",
    "PROJECTS_TABLE",
    "RENEWALS_TABLE",
    "TRACKED_TABLES",
    "table_schema_statements",
]
