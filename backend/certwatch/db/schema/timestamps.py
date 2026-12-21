"""Shared created_at / updated_at column and trigger SQL."""

CREATED_AT_COLUMN = "created_at"
UPDATED_AT_COLUMN = "updated_at"
TIMESTAMP_COLUMN_TYPE = "TIMESTAMPTZ"
SET_UPDATED_AT_FUNCTION = "set_updated_at"

CREATE_SET_UPDATED_AT_FUNCTION = f"""
CREATE OR REPLACE FUNCTION {SET_UPDATED_AT_FUNCTION}()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.{UPDATED_AT_COLUMN} = NOW();
    RETURN NEW;
END;
$$
"""


def timestamp_columns_sql() -> str:
    return (
        f"{CREATED_AT_COLUMN} {TIMESTAMP_COLUMN_TYPE} NOT NULL DEFAULT NOW(),\n"
        f"    {UPDATED_AT_COLUMN} {TIMESTAMP_COLUMN_TYPE} NOT NULL DEFAULT NOW()"
    )


def timestamp_migration_statements(table_name: str) -> tuple[str, ...]:
    return (
        _add_timestamp_column_statement(table_name, CREATED_AT_COLUMN),
        _add_timestamp_column_statement(table_name, UPDATED_AT_COLUMN),
        *_updated_at_trigger_statements(table_name),
    )


def _add_timestamp_column_statement(table_name: str, column_name: str) -> str:
    return (
        f"ALTER TABLE {table_name} "
        f"ADD COLUMN IF NOT EXISTS {column_name} "
        f"{TIMESTAMP_COLUMN_TYPE} NOT NULL DEFAULT NOW()"
    )


def _updated_at_trigger_statements(table_name: str) -> tuple[str, str]:
    trigger_name = f"{table_name}_{SET_UPDATED_AT_FUNCTION}"
    drop_trigger = f"DROP TRIGGER IF EXISTS {trigger_name} ON {table_name}"
    create_trigger = (
        f"CREATE TRIGGER {trigger_name} "
        f"BEFORE UPDATE ON {table_name} "
        f"FOR EACH ROW "
        f"EXECUTE FUNCTION {SET_UPDATED_AT_FUNCTION}()"
    )
    return (drop_trigger, create_trigger)
