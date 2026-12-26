"""Build application services from settings and repositories."""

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
from certwatch.repositories.access_token_repository import PostgresAccessTokenRepository
from certwatch.repositories.account_repository import PostgresAccountRepository
from certwatch.repositories.project_repository import PostgresProjectRepository
from certwatch.services import (
    AssetService,
    DemoSeedDependencies,
    DemoSeedService,
    ExpiryClassifier,
    OwnerService,
    RenewalService,
    ReportService,
)
from certwatch.services.asset_service import AssetServiceDependencies
from certwatch.services.auth_service import AuthService
from certwatch.services.inventory_access import InventoryAccess
from certwatch.services.project_service import ProjectService


@dataclass(frozen=True)
class AppServices:
    owners: OwnerService
    assets: AssetService
    renewals: RenewalService
    reports: ReportService
    demo_seed: DemoSeedService
    auth: AuthService
    projects: ProjectService
    inventory: InventoryAccess


def build_services() -> AppServices:
    settings = load_settings()
    owner_repository = PostgresOwnerRepository(settings)
    asset_repository = PostgresAssetRepository(settings)
    project_repository = PostgresProjectRepository(settings)
    clock = SystemClock()
    expiry = _expiry_classifier(settings.due_soon_days, clock)
    owners = OwnerService(owner_repository)
    assets = AssetService(
        AssetServiceDependencies(
            assets=asset_repository,
            owners=owner_repository,
            projects=project_repository,
            expiry=expiry,
        )
    )
    reports = ReportService(
        asset_repository, owner_repository, project_repository, expiry
    )
    projects = ProjectService(project_repository, owner_repository, assets)
    renewals = _renewal_service(settings, asset_repository, clock)
    auth = AuthService(
        PostgresAccountRepository(settings, owner_repository),
        PostgresAccessTokenRepository(settings),
        clock,
        settings.token_hours,
    )
    _ensure_admin(settings, auth)
    return AppServices(
        owners=owners,
        assets=assets,
        renewals=renewals,
        reports=reports,
        demo_seed=DemoSeedService(
            DemoSeedDependencies(
                owners=owners,
                assets=assets,
                projects=projects,
                auth=auth,
                renewals=renewals,
                clock=clock,
            )
        ),
        auth=auth,
        projects=projects,
        inventory=InventoryAccess(projects, assets),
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


def _ensure_admin(settings: Settings, auth: AuthService) -> None:
    if settings.admin_email == "" or settings.admin_password == "":
        return
    auth.ensure_admin_account(
        settings.admin_email,
        settings.admin_password,
        settings.admin_name,
    )
