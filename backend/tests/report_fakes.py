"""In-memory fakes for report service tests."""

from dataclasses import dataclass
from datetime import date

from certwatch.domain.owner import Owner
from certwatch.services.asset_service import AssetService
from certwatch.services.report_service import ReportService
from tests.asset_fakes import (
    DEFAULT_OWNER_EMAIL,
    DEFAULT_OWNER_ID,
    DEFAULT_OWNER_NAME,
    TEST_TODAY,
    InMemoryAssetRepository,
    asset_service,
    default_expiry_classifier,
)
from tests.owner_fakes import InMemoryOwnerLookup
from tests.project_fakes import projects_with_default

BOB_OWNER_ID = 2
CARA_OWNER_ID = 3
BOB_OWNER_NAME = "Bob Security"
CARA_OWNER_NAME = "Cara Payments"
BOB_OWNER_EMAIL = "bob@example.com"
CARA_OWNER_EMAIL = "cara@example.com"


@dataclass(frozen=True)
class ReportHarness:
    reports: ReportService
    assets: AssetService


def harness_with_default_owner(today: date = TEST_TODAY) -> ReportHarness:
    owners = InMemoryOwnerLookup()
    owners.add(_owner(DEFAULT_OWNER_ID, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL))
    return _harness(owners, today)


def harness_with_named_owners(today: date = TEST_TODAY) -> ReportHarness:
    owners = InMemoryOwnerLookup()
    owners.add(_owner(DEFAULT_OWNER_ID, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL))
    owners.add(_owner(BOB_OWNER_ID, BOB_OWNER_NAME, BOB_OWNER_EMAIL))
    owners.add(_owner(CARA_OWNER_ID, CARA_OWNER_NAME, CARA_OWNER_EMAIL))
    return _harness(owners, today)


def _harness(owners: InMemoryOwnerLookup, today: date) -> ReportHarness:
    assets = InMemoryAssetRepository()
    projects = projects_with_default()
    classifier = default_expiry_classifier(today)
    return ReportHarness(
        reports=ReportService(assets, owners, projects, classifier),
        assets=asset_service(assets, owners, today, projects),
    )


def _owner(owner_id: int, name: str, email: str) -> Owner:
    return Owner(id=owner_id, name=name, email=email)
