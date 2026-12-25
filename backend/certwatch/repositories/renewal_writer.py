"""Write a renewal and the new asset expiry in one transaction."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_transaction
from certwatch.db.session import DatabaseQueryError
from certwatch.domain.asset import Asset
from certwatch.domain.renewal import NewRenewal
from certwatch.errors import CertWatchError
from certwatch.repositories.asset_repository import PostgresAssetRepository
from certwatch.repositories.renewal_repository import PostgresRenewalRepository


class RenewalRepositoryError(CertWatchError):
    """Raised when a renewal database operation fails."""


class PostgresRenewalWriter:
    def __init__(
        self,
        settings: Settings,
        assets: PostgresAssetRepository,
        renewals: PostgresRenewalRepository,
    ) -> None:
        self._settings = settings
        self._assets = assets
        self._renewals = renewals

    def record_renewal_and_update_expiry(self, new_renewal: NewRenewal) -> Asset:
        try:
            return self._write_renewal(new_renewal)
        except DatabaseQueryError as error:
            raise RenewalRepositoryError(
                f"Could not renew asset #{new_renewal.asset_id}."
            ) from error

    def _write_renewal(self, new_renewal: NewRenewal) -> Asset:
        with open_transaction(self._settings) as session:
            self._renewals.add(session, new_renewal)
            return self._assets.update_expiry(
                session, new_renewal.asset_id, new_renewal.new_expiry_date
            )
