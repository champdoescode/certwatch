"""PostgreSQL persistence for renewals."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.session import DatabaseQueryError, DatabaseRow, DatabaseSession
from certwatch.domain.renewal import NewRenewal, Renewal
from certwatch.errors import CertWatchError
from certwatch.repositories.renewal_sql import (
    COLUMN_ASSET_ID,
    COLUMN_ID,
    COLUMN_NEW_EXPIRY_DATE,
    COLUMN_NOTE,
    COLUMN_OLD_EXPIRY_DATE,
    COLUMN_RENEWED_ON,
    INSERT_RENEWAL,
    SELECT_RENEWALS_FOR_ASSET,
)


class RenewalRepositoryError(CertWatchError):
    """Raised when a renewal database operation fails."""


class PostgresRenewalRepository:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def add(self, session: DatabaseSession, new_renewal: NewRenewal) -> Renewal:
        return _renewal_from_row(
            session.require_one(INSERT_RENEWAL, _insert_values(new_renewal))
        )

    def list_for_asset(self, asset_id: int) -> list[Renewal]:
        try:
            return self._fetch_renewals(asset_id)
        except DatabaseQueryError as error:
            raise RenewalRepositoryError(
                f"Could not list renewal history for asset #{asset_id}."
            ) from error

    def _fetch_renewals(self, asset_id: int) -> list[Renewal]:
        with open_connection(self._settings) as session:
            rows = session.fetch_all(SELECT_RENEWALS_FOR_ASSET, (asset_id,))
        return [_renewal_from_row(row) for row in rows]


def _insert_values(new_renewal: NewRenewal) -> tuple[object, ...]:
    return (
        new_renewal.asset_id,
        new_renewal.old_expiry_date,
        new_renewal.new_expiry_date,
        new_renewal.renewed_on,
        new_renewal.note,
    )


def _renewal_from_row(row: DatabaseRow) -> Renewal:
    return Renewal(
        id=row.integer(COLUMN_ID),
        asset_id=row.integer(COLUMN_ASSET_ID),
        old_expiry_date=row.text(COLUMN_OLD_EXPIRY_DATE),
        new_expiry_date=row.text(COLUMN_NEW_EXPIRY_DATE),
        renewed_on=row.text(COLUMN_RENEWED_ON),
        note=row.optional_text(COLUMN_NOTE),
    )
