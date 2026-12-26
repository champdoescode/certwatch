"""Map asset rows and write values for PostgreSQL."""

from certwatch.db.session import DatabaseRow
from certwatch.domain.asset import Asset, AssetUpdate, NewAsset
from certwatch.domain.asset_values import LIFECYCLE_STATUS_ACTIVE
from certwatch.repositories.asset_sql import (
    COLUMN_ASSET_TYPE,
    COLUMN_ENVIRONMENT,
    COLUMN_EXPIRY_DATE,
    COLUMN_ID,
    COLUMN_NAME,
    COLUMN_NOTES,
    COLUMN_OWNER_ID,
    COLUMN_PROJECT_ID,
    COLUMN_SERVICE_NAME,
    COLUMN_STATUS,
)


def insert_values(new_asset: NewAsset) -> tuple[object, ...]:
    return (
        new_asset.name,
        new_asset.asset_type,
        new_asset.environment,
        new_asset.expiry_date,
        new_asset.owner_id,
        new_asset.project_id,
        new_asset.service_name,
        new_asset.notes,
        LIFECYCLE_STATUS_ACTIVE,
    )


def update_values(asset_id: int, asset_update: AssetUpdate) -> tuple[object, ...]:
    return (
        asset_update.name,
        asset_update.asset_type,
        asset_update.environment,
        asset_update.expiry_date,
        asset_update.owner_id,
        asset_update.project_id,
        asset_update.service_name,
        asset_update.notes,
        asset_id,
    )


def asset_from_row(row: DatabaseRow) -> Asset:
    return Asset(
        id=row.integer(COLUMN_ID),
        name=row.text(COLUMN_NAME),
        asset_type=row.text(COLUMN_ASSET_TYPE),
        environment=row.text(COLUMN_ENVIRONMENT),
        expiry_date=row.text(COLUMN_EXPIRY_DATE),
        owner_id=row.integer(COLUMN_OWNER_ID),
        project_id=row.integer(COLUMN_PROJECT_ID),
        service_name=row.text(COLUMN_SERVICE_NAME),
        notes=row.optional_text(COLUMN_NOTES),
        status=row.text(COLUMN_STATUS),
    )
