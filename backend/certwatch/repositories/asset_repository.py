"""PostgreSQL persistence for assets."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.session import (
    DatabaseQueryError,
    DatabaseSession,
    ForeignKeyConstraintError,
    MissingDatabaseRowError,
)
from certwatch.domain.asset import Asset, AssetUpdate, NewAsset
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.errors import CertWatchError
from certwatch.repositories.asset_mapping import (
    asset_from_row,
    insert_values,
    update_values,
)
from certwatch.repositories.asset_sql import (
    INSERT_ASSET,
    SELECT_ASSET_BY_ID,
    SELECT_ASSETS,
    UPDATE_ASSET,
    UPDATE_ASSET_EXPIRY,
    UPDATE_ASSET_OWNER,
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

    def update_owner(self, asset_id: int, owner_id: int) -> Asset:
        try:
            return self._update_owner(asset_id, owner_id)
        except ForeignKeyConstraintError as error:
            raise OwnerNotFoundError(owner_id) from error
        except DatabaseQueryError as error:
            raise AssetRepositoryError(
                f"Could not update owner for asset #{asset_id}."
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
            row = session.require_one(INSERT_ASSET, insert_values(new_asset))
            session.commit()
        return asset_from_row(row)

    def _fetch_assets(self) -> list[Asset]:
        with open_connection(self._settings) as session:
            rows = session.fetch_all(SELECT_ASSETS)
        return [asset_from_row(row) for row in rows]

    def _fetch_asset(self, asset_id: int) -> Asset:
        try:
            return self._fetch_asset_row(asset_id)
        except MissingDatabaseRowError as error:
            raise AssetNotFoundError(asset_id) from error

    def _fetch_asset_row(self, asset_id: int) -> Asset:
        with open_connection(self._settings) as session:
            return asset_from_row(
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
                UPDATE_ASSET, update_values(asset_id, asset_update)
            )
            session.commit()
        return asset_from_row(row)

    def _update_owner(self, asset_id: int, owner_id: int) -> Asset:
        try:
            return self._update_owner_row(asset_id, owner_id)
        except MissingDatabaseRowError as error:
            raise AssetNotFoundError(asset_id) from error

    def _update_owner_row(self, asset_id: int, owner_id: int) -> Asset:
        with open_connection(self._settings) as session:
            row = session.require_one(
                UPDATE_ASSET_OWNER, (owner_id, asset_id)
            )
            session.commit()
        return asset_from_row(row)

    def _update_expiry_row(
        self, session: DatabaseSession, asset_id: int, expiry_date: str
    ) -> Asset:
        return asset_from_row(
            session.require_one(UPDATE_ASSET_EXPIRY, (expiry_date, asset_id))
        )

