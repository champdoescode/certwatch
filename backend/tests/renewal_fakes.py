"""In-memory fakes for renewal service tests."""

from dataclasses import dataclass

from certwatch.domain.asset import Asset
from certwatch.domain.owner import Owner
from certwatch.domain.renewal import NewRenewal, Renewal
from certwatch.services.renewal_service import RenewalService
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    asset_service,
)
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerLookup

DEFAULT_OWNER_ID = 1
DEFAULT_OWNER_NAME = "Alice Platform"
DEFAULT_OWNER_EMAIL = "alice@example.com"


@dataclass(frozen=True)
class RenewalHarness:
    service: RenewalService
    assets: InMemoryAssetRepository
    store: "InMemoryRenewalStore"
    asset: Asset


class InMemoryRenewalStore:
    def __init__(self, assets: InMemoryAssetRepository) -> None:
        self._assets = assets
        self.recorded_renewals: list[Renewal] = []
        self._next_id = 1

    def record_renewal_and_update_expiry(self, new_renewal: NewRenewal) -> Asset:
        self._assets.get_by_id(new_renewal.asset_id)
        recorded = _recorded_renewal(self._next_id, new_renewal)
        updated_asset = self._assets.update_expiry(
            new_renewal.asset_id, new_renewal.new_expiry_date
        )
        self.recorded_renewals.append(recorded)
        self._next_id += 1
        return updated_asset

    def list_for_asset(self, asset_id: int) -> list[Renewal]:
        return [
            renewal
            for renewal in self.recorded_renewals
            if renewal.asset_id == asset_id
        ]


def harness_with_asset() -> RenewalHarness:
    assets = InMemoryAssetRepository()
    owners = InMemoryOwnerLookup()
    owners.add(
        Owner(
            id=DEFAULT_OWNER_ID,
            name=DEFAULT_OWNER_NAME,
            email=DEFAULT_OWNER_EMAIL,
        )
    )
    saved_asset = asset_service(assets, owners).add_asset(valid_new_asset())
    store = InMemoryRenewalStore(assets)
    return RenewalHarness(
        service=RenewalService(assets, store, FixedClock(TEST_TODAY)),
        assets=assets,
        store=store,
        asset=saved_asset,
    )


def _recorded_renewal(renewal_id: int, new_renewal: NewRenewal) -> Renewal:
    return Renewal(
        id=renewal_id,
        asset_id=new_renewal.asset_id,
        old_expiry_date=new_renewal.old_expiry_date,
        new_expiry_date=new_renewal.new_expiry_date,
        renewed_on=new_renewal.renewed_on,
        note=new_renewal.note,
    )
