"""Renewal writes and history reads behind one store."""

from certwatch.domain.asset import Asset
from certwatch.domain.renewal import NewRenewal, Renewal
from certwatch.repositories.renewal_repository import PostgresRenewalRepository
from certwatch.repositories.renewal_writer import PostgresRenewalWriter


class PostgresRenewalStore:
    def __init__(
        self,
        writer: PostgresRenewalWriter,
        renewals: PostgresRenewalRepository,
    ) -> None:
        self._writer = writer
        self._renewals = renewals

    def record_renewal_and_update_expiry(self, new_renewal: NewRenewal) -> Asset:
        return self._writer.record_renewal_and_update_expiry(new_renewal)

    def list_for_asset(self, asset_id: int) -> list[Renewal]:
        return self._renewals.list_for_asset(asset_id)
