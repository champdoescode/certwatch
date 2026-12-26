"""In-memory harness for demo seed tests."""

from dataclasses import dataclass
from datetime import date

from certwatch.services.asset_service import AssetService, AssetServiceDependencies
from certwatch.services.auth_service import AuthService
from certwatch.services.demo_seed_service import (
    DemoSeedDependencies,
    DemoSeedService,
)
from certwatch.services.owner_service import OwnerService
from certwatch.services.project_service import ProjectService
from certwatch.services.renewal_service import RenewalService
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    default_expiry_classifier,
)
from tests.auth_fakes import (
    TEST_TOKEN_HOURS,
    InMemoryAccessTokenRepository,
    InMemoryAccountRepository,
)
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerRepository
from tests.project_fakes import InMemoryProjectRepository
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
    project_repository = InMemoryProjectRepository()
    clock = FixedClock(today)
    owners = OwnerService(owner_repository)
    assets = AssetService(
        AssetServiceDependencies(
            assets=asset_repository,
            owners=owner_repository,
            projects=project_repository,
            expiry=default_expiry_classifier(today),
        )
    )
    projects = ProjectService(project_repository, owner_repository, assets)
    renewals = RenewalService(
        asset_repository,
        InMemoryRenewalStore(asset_repository),
        clock,
    )
    auth = AuthService(
        InMemoryAccountRepository(),
        InMemoryAccessTokenRepository(),
        clock,
        TEST_TOKEN_HOURS,
    )
    return DemoSeedHarness(
        seed=DemoSeedService(
            DemoSeedDependencies(
                owners=owners,
                assets=assets,
                projects=projects,
                auth=auth,
                renewals=renewals,
                clock=clock,
            )
        ),
        owners=owners,
        assets=assets,
        renewals=renewals,
        today=today,
    )
