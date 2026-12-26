"""Checks for PostgreSQL schema bootstrap."""

from certwatch.db.schema import (
    ACCESS_TOKENS_TABLE,
    ACCOUNTS_TABLE,
    ASSETS_TABLE,
    CREATED_AT_COLUMN,
    OWNERS_TABLE,
    PROJECTS_TABLE,
    RENEWALS_TABLE,
    SCHEMA_STATEMENTS,
    TRACKED_TABLES,
    UPDATED_AT_COLUMN,
    apply_schema,
)
from certwatch.domain.asset_values import LIFECYCLE_STATUS_ACTIVE

FORBIDDEN_SECRET_COLUMNS = (
    "secret_value",
    "token_value",
    "private_key",
)
RAW_PASSWORD_COLUMN = "password TEXT"
CREATE_TABLE_PREFIX = "create table"


class RecordingConnection:
    def __init__(self) -> None:
        self.executed_statements: list[str] = []
        self.committed = False

    def execute(self, statement: str) -> None:
        self.executed_statements.append(statement)

    def commit(self) -> None:
        self.committed = True


def test_schema_creates_owners_assets_and_renewals_tables() -> None:
    schema_sql = "\n".join(SCHEMA_STATEMENTS).lower()

    assert f"create table if not exists {OWNERS_TABLE}" in schema_sql
    assert f"create table if not exists {PROJECTS_TABLE}" in schema_sql
    assert f"create table if not exists {ACCOUNTS_TABLE}" in schema_sql
    assert f"create table if not exists {ACCESS_TOKENS_TABLE}" in schema_sql
    assert f"create table if not exists {ASSETS_TABLE}" in schema_sql
    assert f"create table if not exists {RENEWALS_TABLE}" in schema_sql


def test_each_create_table_includes_created_at_and_updated_at() -> None:
    create_statements = [
        statement.lower()
        for statement in SCHEMA_STATEMENTS
        if statement.lower().lstrip().startswith(CREATE_TABLE_PREFIX)
    ]

    assert len(create_statements) == len(TRACKED_TABLES)
    for statement in create_statements:
        assert CREATED_AT_COLUMN in statement
        assert UPDATED_AT_COLUMN in statement


def test_schema_adds_timestamp_columns_to_existing_tables() -> None:
    schema_sql = "\n".join(SCHEMA_STATEMENTS).lower()

    for table_name in TRACKED_TABLES:
        created_at_alter = (
            f"alter table {table_name} add column if not exists {CREATED_AT_COLUMN}"
        )
        updated_at_alter = (
            f"alter table {table_name} add column if not exists {UPDATED_AT_COLUMN}"
        )
        assert created_at_alter in schema_sql
        assert updated_at_alter in schema_sql


def test_schema_does_not_store_secret_value_columns() -> None:
    schema_sql = "\n".join(SCHEMA_STATEMENTS).lower()

    for column_name in FORBIDDEN_SECRET_COLUMNS:
        assert column_name not in schema_sql
    assert RAW_PASSWORD_COLUMN not in schema_sql
    assert "password_hash" in schema_sql


def test_schema_defaults_new_assets_to_active() -> None:
    schema_sql = "\n".join(SCHEMA_STATEMENTS).lower()

    assert f"default '{LIFECYCLE_STATUS_ACTIVE}'" in schema_sql


def test_apply_schema_runs_every_statement_and_commits() -> None:
    connection = RecordingConnection()

    apply_schema(connection)

    assert connection.executed_statements == list(SCHEMA_STATEMENTS)
    assert connection.committed is True
