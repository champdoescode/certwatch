"""In-memory application services for HTTP API tests."""

from fastapi.testclient import TestClient

from certwatch.api.app import create_app
from certwatch.api.api_messages import AUTH_LOGIN_PATH, OWNERS_PATH, PROJECTS_PATH
from certwatch.service_wiring import AppServices
from certwatch.services.asset_service import AssetService, AssetServiceDependencies
from certwatch.services.auth_service import AuthService
from certwatch.services.demo_seed_service import (
    DemoSeedDependencies,
    DemoSeedService,
)
from certwatch.services.inventory_access import InventoryAccess
from certwatch.services.owner_service import OwnerService
from certwatch.services.project_service import ProjectService
from certwatch.services.renewal_service import RenewalService
from certwatch.services.report_service import ReportService
from tests.asset_fakes import (
    TEST_TODAY,
    InMemoryAssetRepository,
    default_expiry_classifier,
)
from tests.auth_fakes import (
    TEST_ADMIN_EMAIL,
    TEST_ADMIN_NAME,
    TEST_ADMIN_PASSWORD,
    TEST_OWNER_PASSWORD,
    TEST_TOKEN_HOURS,
    InMemoryAccessTokenRepository,
    InMemoryAccountRepository,
)
from tests.project_fakes import DEFAULT_PROJECT_NAME
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerRepository
from tests.project_fakes import InMemoryProjectRepository
from tests.renewal_fakes import InMemoryRenewalStore


def app_services() -> AppServices:
    owner_repository = InMemoryOwnerRepository()
    asset_repository = InMemoryAssetRepository()
    project_repository = InMemoryProjectRepository()
    clock = FixedClock(TEST_TODAY)
    expiry = default_expiry_classifier(TEST_TODAY)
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
    auth.ensure_admin_account(
        TEST_ADMIN_EMAIL, TEST_ADMIN_PASSWORD, TEST_ADMIN_NAME
    )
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


def api_client() -> TestClient:
    client = TestClient(create_app(app_services()))
    login_as_admin(client)
    return client


def login_as_admin(client: TestClient) -> str:
    return login(client, TEST_ADMIN_EMAIL, TEST_ADMIN_PASSWORD)


def seed_owner(
    client: TestClient, name: str, email: str, password: str = TEST_OWNER_PASSWORD
) -> None:
    client.post(
        OWNERS_PATH,
        json={"name": name, "email": email, "password": password},
    )


def seed_owner_and_project(
    client: TestClient, name: str, email: str
) -> None:
    seed_owner(client, name, email)
    client.post(
        PROJECTS_PATH,
        json={"name": DEFAULT_PROJECT_NAME, "owner_id": 1},
    )


def login(client: TestClient, email: str, password: str) -> str:
    response = client.post(
        AUTH_LOGIN_PATH, json={"email": email, "password": password}
    )
    token = str(response.json()["token"])
    client.headers["Authorization"] = f"Bearer {token}"
    return token
