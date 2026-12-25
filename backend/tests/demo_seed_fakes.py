"""In-memory harness for demo seed tests."""

from dataclasses import dataclass
from datetime import date

from certwatch.services.asset_service import AssetService
from certwatch.services.demo_seed_service import (
    DemoSeedDependencies,
    DemoSeedService,
)
from certwatch.services.owner_service import OwnerService
from certwatch.services.renewal_service import RenewalService
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    default_expiry_classifier,
)
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerRepository
from tests.renewal_fakes import InMemoryRenewalStore


@dataclass(frozen=True)
class DemoSeedHarness:
    seed: DemoSeedService
    owners: OwnerService
    assets: AssetService
    renewals: RenewalService
    today: date


def demo_seed_harness(today: date = TEST_TODAY) -> DemoSeedHarness:
    owner_repository = InMemoryOwnerRepository()
    asset_repository = InMemoryAssetRepository()
    clock = FixedClock(today)
    owners = OwnerService(owner_repository)
    assets = AssetService(
        asset_repository,
        owner_repository,
        default_expiry_classifier(today),
    )
    renewals = RenewalService(
        asset_repository,
        InMemoryRenewalStore(asset_repository),
        clock,
    )
    return DemoSeedHarness(
        seed=DemoSeedService(
            DemoSeedDependencies(
                owners=owners,
                assets=assets,
                renewals=renewals,
                clock=clock,
            )
        ),
        owners=owners,
        assets=assets,
        renewals=renewals,
        today=today,
    )
