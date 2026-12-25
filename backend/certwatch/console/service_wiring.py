"""Build console services from settings and repositories."""

from dataclasses import dataclass

from certwatch.clock import SystemClock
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


def build_console_services() -> ConsoleServices:
    settings = load_settings()
    owner_repository = PostgresOwnerRepository(settings)
    asset_repository = PostgresAssetRepository(settings)
    expiry = _expiry_classifier(settings.due_soon_days)
    return ConsoleServices(
        owners=OwnerService(owner_repository),
        assets=AssetService(
            asset_repository,
            owner_repository,
            expiry,
        ),
        renewals=_renewal_service(settings, asset_repository),
        reports=ReportService(asset_repository, owner_repository, expiry),
    )


def _expiry_classifier(due_soon_days: int) -> ExpiryClassifier:
    return ExpiryClassifier(
        DefaultExpiryPolicy(due_soon_days),
        SystemClock(),
    )


def _renewal_service(
    settings: Settings, asset_repository: PostgresAssetRepository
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
        SystemClock(),
    )
