"""PostgreSQL persistence for renewals."""

from certwatch.db.session import DatabaseRow, DatabaseSession
from certwatch.domain.renewal import NewRenewal, Renewal
from certwatch.repositories.renewal_sql import (
    COLUMN_ASSET_ID,
    COLUMN_ID,
    COLUMN_NEW_EXPIRY_DATE,
    COLUMN_NOTE,
    COLUMN_OLD_EXPIRY_DATE,
    COLUMN_RENEWED_ON,
    INSERT_RENEWAL,
)


class PostgresRenewalRepository:
    def add(self, session: DatabaseSession, new_renewal: NewRenewal) -> Renewal:
        return _renewal_from_row(
            session.require_one(INSERT_RENEWAL, _insert_values(new_renewal))
        )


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
