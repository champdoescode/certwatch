"""PostgreSQL persistence for assets."""

from typing import Protocol

import psycopg

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.schema.tables.assets import ASSETS_TABLE
from certwatch.domain.asset import (
    LIFECYCLE_STATUS_ACTIVE,
    Asset,
    AssetUpdate,
    NewAsset,
)
from certwatch.domain.errors import AssetNotFoundError, OwnerNotFoundError

ASSET_COLUMNS = (
    "id, name, asset_type, environment, expiry_date, "
    "owner_id, service_name, notes, status"
)
INSERT_ASSET = (
    f"INSERT INTO {ASSETS_TABLE} ("
    f"name, asset_type, environment, expiry_date, "
    f"owner_id, service_name, notes, status"
    f") VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
    f"RETURNING {ASSET_COLUMNS}"
)
SELECT_ASSETS = (
    f"SELECT {ASSET_COLUMNS} FROM {ASSETS_TABLE} ORDER BY name, id"
)
SELECT_ASSET_BY_ID = f"SELECT {ASSET_COLUMNS} FROM {ASSETS_TABLE} WHERE id = %s"
UPDATE_ASSET = (
    f"UPDATE {ASSETS_TABLE} SET "
    f"name = %s, asset_type = %s, environment = %s, expiry_date = %s, "
    f"owner_id = %s, service_name = %s, notes = %s "
    f"WHERE id = %s "
    f"RETURNING {ASSET_COLUMNS}"
)


class AssetRepositoryError(RuntimeError):
    """Raised when an asset database operation fails."""


class AssetStore(Protocol):
    def add(self, new_asset: NewAsset) -> Asset: ...

    def list_all(self) -> list[Asset]: ...

    def get_by_id(self, asset_id: int) -> Asset: ...

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset: ...


class PostgresAssetRepository:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def add(self, new_asset: NewAsset) -> Asset:
        try:
            return self._insert_asset(new_asset)
        except psycopg.errors.ForeignKeyViolation as error:
            raise OwnerNotFoundError(new_asset.owner_id) from error
        except psycopg.Error as error:
            raise AssetRepositoryError(
                f"Could not add asset '{new_asset.name}'."
            ) from error

    def list_all(self) -> list[Asset]:
        try:
            return self._fetch_assets()
        except psycopg.Error as error:
            raise AssetRepositoryError("Could not list assets.") from error

    def get_by_id(self, asset_id: int) -> Asset:
        try:
            return self._fetch_asset(asset_id)
        except psycopg.Error as error:
            raise AssetRepositoryError(
                f"Could not load asset #{asset_id}."
            ) from error

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        try:
            return self._update_asset(asset_id, asset_update)
        except psycopg.errors.ForeignKeyViolation as error:
            raise OwnerNotFoundError(asset_update.owner_id) from error
        except psycopg.Error as error:
            raise AssetRepositoryError(
                f"Could not update asset #{asset_id}."
            ) from error

    def _insert_asset(self, new_asset: NewAsset) -> Asset:
        with open_connection(self._settings) as connection:
            row = connection.execute(
                INSERT_ASSET, _insert_values(new_asset)
            ).fetchone()
            connection.commit()
        if row is None:
            raise AssetRepositoryError(
                f"Asset write for '{new_asset.name}' returned no row."
            )
        return _asset_from_row(row)

    def _fetch_assets(self) -> list[Asset]:
        with open_connection(self._settings) as connection:
            rows = connection.execute(SELECT_ASSETS).fetchall()
        return [_asset_from_row(row) for row in rows]

    def _fetch_asset(self, asset_id: int) -> Asset:
        with open_connection(self._settings) as connection:
            row = connection.execute(SELECT_ASSET_BY_ID, (asset_id,)).fetchone()
        if row is None:
            raise AssetNotFoundError(asset_id)
        return _asset_from_row(row)

    def _update_asset(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        with open_connection(self._settings) as connection:
            row = connection.execute(
                UPDATE_ASSET, _update_values(asset_id, asset_update)
            ).fetchone()
            connection.commit()
        if row is None:
            raise AssetNotFoundError(asset_id)
        return _asset_from_row(row)


def _insert_values(new_asset: NewAsset) -> tuple[object, ...]:
    return (
        new_asset.name,
        new_asset.asset_type,
        new_asset.environment,
        new_asset.expiry_date,
        new_asset.owner_id,
        new_asset.service_name,
        new_asset.notes,
        LIFECYCLE_STATUS_ACTIVE,
    )


def _update_values(asset_id: int, asset_update: AssetUpdate) -> tuple[object, ...]:
    return (
        asset_update.name,
        asset_update.asset_type,
        asset_update.environment,
        asset_update.expiry_date,
        asset_update.owner_id,
        asset_update.service_name,
        asset_update.notes,
        asset_id,
    )


def _asset_from_row(row: tuple[object, ...]) -> Asset:
    (
        asset_id,
        name,
        asset_type,
        environment,
        expiry_date,
        owner_id,
        service_name,
        notes,
        status,
    ) = row
    return Asset(
        id=int(asset_id),
        name=str(name),
        asset_type=str(asset_type),
        environment=str(environment),
        expiry_date=str(expiry_date),
        owner_id=int(owner_id),
        service_name=str(service_name),
        notes=_notes_text(notes),
        status=str(status),
    )


def _notes_text(notes: object) -> str:
    if notes is None:
        return ""
    return str(notes)
