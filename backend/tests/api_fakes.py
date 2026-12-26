"""In-memory application services for HTTP API tests."""

from fastapi.testclient import TestClient

from certwatch.api.app import create_app
from certwatch.service_wiring import AppServices
from certwatch.services.asset_service import AssetService
from certwatch.services.demo_seed_service import (
    DemoSeedDependencies,
    DemoSeedService,
)
from certwatch.services.owner_service import OwnerService
from certwatch.services.renewal_service import RenewalService
from certwatch.services.report_service import ReportService
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    default_expiry_classifier,
)
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerRepository
from tests.renewal_fakes import InMemoryRenewalStore


def app_services() -> AppServices:
    owner_repository = InMemoryOwnerRepository()
    asset_repository = InMemoryAssetRepository()
    clock = FixedClock(TEST_TODAY)
    expiry = default_expiry_classifier(TEST_TODAY)
    owners = OwnerService(owner_repository)
    assets = AssetService(asset_repository, owner_repository, expiry)
    renewals = RenewalService(
        asset_repository,
        InMemoryRenewalStore(asset_repository),
        clock,
    )
    return AppServices(
        owners=owners,
        assets=assets,
        renewals=renewals,
        reports=ReportService(asset_repository, owner_repository, expiry),
        demo_seed=DemoSeedService(
            DemoSeedDependencies(
                owners=owners,
                assets=assets,
                renewals=renewals,
                clock=clock,
            )
        ),
    )


def api_client() -> TestClient:
    return TestClient(create_app(app_services()))
