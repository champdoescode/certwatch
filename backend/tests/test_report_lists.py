"""Checks for owner and environment report lists."""

from datetime import date

import pytest

from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.asset_values import (
    ENVIRONMENT_DEV,
    ENVIRONMENT_PROD,
    ENVIRONMENT_QA,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.domain.owner_errors import OwnerNotFoundError
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_ID, DEFAULT_OWNER_NAME
from tests.report_fakes import (
    BOB_OWNER_ID,
    ReportHarness,
    harness_with_default_owner,
    harness_with_named_owners,
)

MISSING_OWNER_ID = 7
INVALID_ENVIRONMENT = "staging"
PADDED_ENVIRONMENT = "  prod  "
OVERDUE_EXPIRY_DATE = "2026-12-21"
OK_EXPIRY_DATE = "2027-01-15"
LATER_TODAY = date(2027, 2, 1)
ALICE_ASSET_NAME = "api.company.com TLS"
BOB_ASSET_NAME = "GitHub Actions deploy token"
QA_ASSET_NAME = "staging.internal TLS"
DEV_ASSET_NAME = "dev.internal TLS"


def test_list_assets_for_owner_returns_only_that_owners_assets() -> None:
    harness = _harness_with_alice_and_bob_assets()

    assets = harness.reports.list_assets_for_owner(DEFAULT_OWNER_ID)

    assert [asset.name for asset in assets] == [ALICE_ASSET_NAME]


def test_list_assets_for_owner_includes_the_owner_name() -> None:
    harness = harness_with_default_owner()
    harness.assets.add_asset(valid_new_asset())

    assets = harness.reports.list_assets_for_owner(DEFAULT_OWNER_ID)

    assert assets[0].owner_name == DEFAULT_OWNER_NAME


def test_list_assets_for_owner_classifies_expiry() -> None:
    harness = harness_with_default_owner()
    harness.assets.add_asset(valid_new_asset(expiry_date=OVERDUE_EXPIRY_DATE))

    assets = harness.reports.list_assets_for_owner(DEFAULT_OWNER_ID)

    assert assets[0].expiry_status == EXPIRY_STATUS_OVERDUE


def test_list_assets_for_owner_returns_empty_when_the_owner_has_no_assets() -> None:
    harness = harness_with_named_owners()
    harness.assets.add_asset(valid_new_asset(owner_id=DEFAULT_OWNER_ID))

    assets = harness.reports.list_assets_for_owner(BOB_OWNER_ID)

    assert assets == []


def test_list_assets_for_owner_keeps_name_order() -> None:
    harness = harness_with_default_owner()
    harness.assets.add_asset(valid_new_asset(name=ALICE_ASSET_NAME))
    harness.assets.add_asset(valid_new_asset(name=BOB_ASSET_NAME))

    assets = harness.reports.list_assets_for_owner(DEFAULT_OWNER_ID)

    assert [asset.name for asset in assets] == [
        BOB_ASSET_NAME,
        ALICE_ASSET_NAME,
    ]


def test_list_assets_for_owner_rejects_a_missing_owner() -> None:
    harness = harness_with_default_owner()

    with pytest.raises(OwnerNotFoundError, match=str(MISSING_OWNER_ID)):
        harness.reports.list_assets_for_owner(MISSING_OWNER_ID)


def test_list_assets_for_environment_returns_only_that_environment() -> None:
    harness = _harness_with_mixed_environments()

    assets = harness.reports.list_assets_for_environment(ENVIRONMENT_PROD)

    assert [asset.name for asset in assets] == [ALICE_ASSET_NAME]


def test_list_assets_for_environment_trims_the_environment() -> None:
    harness = harness_with_default_owner()
    harness.assets.add_asset(valid_new_asset(environment=ENVIRONMENT_PROD))

    assets = harness.reports.list_assets_for_environment(PADDED_ENVIRONMENT)

    assert [asset.environment for asset in assets] == [ENVIRONMENT_PROD]


def test_list_assets_for_environment_returns_empty_when_none_match() -> None:
    harness = harness_with_default_owner()
    harness.assets.add_asset(valid_new_asset(environment=ENVIRONMENT_PROD))

    assets = harness.reports.list_assets_for_environment(ENVIRONMENT_QA)

    assert assets == []


def test_list_assets_for_environment_classifies_with_the_injected_clock() -> None:
    harness = harness_with_default_owner(today=LATER_TODAY)
    harness.assets.add_asset(
        valid_new_asset(
            environment=ENVIRONMENT_PROD,
            expiry_date=OK_EXPIRY_DATE,
        )
    )

    assets = harness.reports.list_assets_for_environment(ENVIRONMENT_PROD)

    assert assets[0].expiry_status == EXPIRY_STATUS_OVERDUE


def test_list_assets_for_environment_rejects_an_unknown_environment() -> None:
    harness = harness_with_default_owner()

    with pytest.raises(AssetValidationError, match="environment"):
        harness.reports.list_assets_for_environment(INVALID_ENVIRONMENT)


def _harness_with_alice_and_bob_assets() -> ReportHarness:
    harness = harness_with_named_owners()
    harness.assets.add_asset(
        valid_new_asset(name=ALICE_ASSET_NAME, owner_id=DEFAULT_OWNER_ID)
    )
    harness.assets.add_asset(
        valid_new_asset(name=BOB_ASSET_NAME, owner_id=BOB_OWNER_ID)
    )
    return harness


def _harness_with_mixed_environments() -> ReportHarness:
    harness = harness_with_default_owner()
    harness.assets.add_asset(
        valid_new_asset(name=DEV_ASSET_NAME, environment=ENVIRONMENT_DEV)
    )
    harness.assets.add_asset(
        valid_new_asset(name=QA_ASSET_NAME, environment=ENVIRONMENT_QA)
    )
    harness.assets.add_asset(
        valid_new_asset(name=ALICE_ASSET_NAME, environment=ENVIRONMENT_PROD)
    )
    return harness
