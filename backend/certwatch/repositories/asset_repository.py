"""PostgreSQL persistence for assets."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.session import (
    DatabaseQueryError,
    DatabaseRow,
    DatabaseSession,
    ForeignKeyConstraintError,
    MissingDatabaseRowError,
)
from certwatch.domain.asset import Asset, AssetUpdate, NewAsset
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.asset_values import LIFECYCLE_STATUS_ACTIVE
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.errors import CertWatchError
from certwatch.repositories.asset_sql import (
    COLUMN_ASSET_TYPE,
    COLUMN_ENVIRONMENT,
    COLUMN_EXPIRY_DATE,
    COLUMN_ID,
    COLUMN_NAME,
    COLUMN_NOTES,
    COLUMN_OWNER_ID,
    COLUMN_SERVICE_NAME,
    COLUMN_STATUS,
    INSERT_ASSET,
    SELECT_ASSET_BY_ID,
    SELECT_ASSETS,
    UPDATE_ASSET,
    UPDATE_ASSET_EXPIRY,
)


class AssetRepositoryError(CertWatchError):
    """Raised when an asset database operation fails."""


class PostgresAssetRepository:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def add(self, new_asset: NewAsset) -> Asset:
        try:
            return self._insert_asset(new_asset)
        except ForeignKeyConstraintError as error:
            raise OwnerNotFoundError(new_asset.owner_id) from error
        except DatabaseQueryError as error:
            raise AssetRepositoryError(
                f"Could not add asset '{new_asset.name}'."
            ) from error

    def list_all(self) -> list[Asset]:
        try:
            return self._fetch_assets()
        except DatabaseQueryError as error:
            raise AssetRepositoryError("Could not list assets.") from error

    def get_by_id(self, asset_id: int) -> Asset:
        try:
            return self._fetch_asset(asset_id)
        except DatabaseQueryError as error:
            raise AssetRepositoryError(
                f"Could not load asset #{asset_id}."
            ) from error

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        try:
            return self._update_asset(asset_id, asset_update)
        except ForeignKeyConstraintError as error:
            raise OwnerNotFoundError(asset_update.owner_id) from error
        except DatabaseQueryError as error:
            raise AssetRepositoryError(
                f"Could not update asset #{asset_id}."
            ) from error

    def update_expiry(
        self, session: DatabaseSession, asset_id: int, expiry_date: str
    ) -> Asset:
        try:
            return self._update_expiry_row(session, asset_id, expiry_date)
        except MissingDatabaseRowError as error:
            raise AssetNotFoundError(asset_id) from error

    def _insert_asset(self, new_asset: NewAsset) -> Asset:
        try:
            return self._insert_asset_row(new_asset)
        except MissingDatabaseRowError as error:
            raise AssetRepositoryError(
                f"Asset write for '{new_asset.name}' returned no row."
            ) from error

    def _insert_asset_row(self, new_asset: NewAsset) -> Asset:
        with open_connection(self._settings) as session:
            row = session.require_one(INSERT_ASSET, _insert_values(new_asset))
            session.commit()
        return _asset_from_row(row)

    def _fetch_assets(self) -> list[Asset]:
        with open_connection(self._settings) as session:
            rows = session.fetch_all(SELECT_ASSETS)
        return [_asset_from_row(row) for row in rows]

    def _fetch_asset(self, asset_id: int) -> Asset:
        try:
            return self._fetch_asset_row(asset_id)
        except MissingDatabaseRowError as error:
            raise AssetNotFoundError(asset_id) from error

    def _fetch_asset_row(self, asset_id: int) -> Asset:
        with open_connection(self._settings) as session:
            return _asset_from_row(
                session.require_one(SELECT_ASSET_BY_ID, (asset_id,))
            )

    def _update_asset(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        try:
            return self._update_asset_row(asset_id, asset_update)
        except MissingDatabaseRowError as error:
            raise AssetNotFoundError(asset_id) from error

    def _update_asset_row(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        with open_connection(self._settings) as session:
            row = session.require_one(
                UPDATE_ASSET, _update_values(asset_id, asset_update)
            )
            session.commit()
        return _asset_from_row(row)

    def _update_expiry_row(
        self, session: DatabaseSession, asset_id: int, expiry_date: str
    ) -> Asset:
        return _asset_from_row(
            session.require_one(UPDATE_ASSET_EXPIRY, (expiry_date, asset_id))
        )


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


def _asset_from_row(row: DatabaseRow) -> Asset:
    return Asset(
        id=row.integer(COLUMN_ID),
        name=row.text(COLUMN_NAME),
        asset_type=row.text(COLUMN_ASSET_TYPE),
        environment=row.text(COLUMN_ENVIRONMENT),
        expiry_date=row.text(COLUMN_EXPIRY_DATE),
        owner_id=row.integer(COLUMN_OWNER_ID),
        service_name=row.text(COLUMN_SERVICE_NAME),
        notes=row.optional_text(COLUMN_NOTES),
        status=row.text(COLUMN_STATUS),
    )
