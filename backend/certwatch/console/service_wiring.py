"""Build console services from settings and repositories."""

from dataclasses import dataclass

from certwatch.clock import Clock, SystemClock
from certwatch.config import Settings, load_settings
from certwatch.policies import DefaultExpiryPolicy
from certwatch.repositories import (
    PostgresAssetRepository,
    PostgresOwnerRepository,
    PostgresRenewalRepository,
    PostgresRenewalStore,
    PostgresRenewalWriter,
)
from certwatch.services import (
    AssetService,
    DemoSeedDependencies,
    DemoSeedService,
    ExpiryClassifier,
    OwnerService,
    RenewalService,
    ReportService,
)


@dataclass(frozen=True)
class ConsoleServices:
    owners: OwnerService
    assets: AssetService
    renewals: RenewalService
    reports: ReportService
    demo_seed: DemoSeedService


def build_console_services() -> ConsoleServices:
    settings = load_settings()
    owner_repository = PostgresOwnerRepository(settings)
    asset_repository = PostgresAssetRepository(settings)
    clock = SystemClock()
    expiry = _expiry_classifier(settings.due_soon_days, clock)
    owners = OwnerService(owner_repository)
    assets = AssetService(
        asset_repository,
        owner_repository,
        expiry,
    )
    renewals = _renewal_service(settings, asset_repository, clock)
    return ConsoleServices(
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


def _expiry_classifier(due_soon_days: int, clock: Clock) -> ExpiryClassifier:
    return ExpiryClassifier(
        DefaultExpiryPolicy(due_soon_days),
        clock,
    )


def _renewal_service(
    settings: Settings,
    asset_repository: PostgresAssetRepository,
    clock: Clock,
) -> RenewalService:
    renewal_repository = PostgresRenewalRepository(settings)
    return RenewalService(
        asset_repository,
        PostgresRenewalStore(
            PostgresRenewalWriter(
                settings,
                asset_repository,
                renewal_repository,
            ),
            renewal_repository,
        ),
        clock,
    )
