"""Checks for loading sample demo data."""

from datetime import timedelta

import pytest

from certwatch.domain.asset import AssetView
from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import DuplicateOwnerEmailError
from certwatch.domain.renewal import Renewal
from certwatch.services.demo_seed_data import (
    ALICE_EMAIL,
    DEMO_ASSETS,
    DEMO_OWNERS,
    DEMO_RENEWALS,
    EVAN_EMAIL,
    GITHUB_DEPLOY_TOKEN_NAME,
    OK_IN_FORTY_DAYS,
    OVERDUE_BY_THREE_DAYS,
    OVERDUE_BY_TWENTY_DAYS,
    PAYMENT_GATEWAY_SECRET_NAME,
    PAYMENTS_REVIEW_NOTE,
)
from tests.demo_seed_fakes import DemoSeedHarness, demo_seed_harness

OVERDUE_ASSET_COUNT = 2
DUE_SOON_ASSET_COUNT = 5
EXPECTED_OWNER_COUNT = len(DEMO_OWNERS)
EXPECTED_ASSET_COUNT = len(DEMO_ASSETS)
EXPECTED_RENEWAL_COUNT = len(DEMO_RENEWALS)
EMPTY_ASSET_LIST: list[AssetView] = []


def test_load_demo_data_saves_the_sample_owners() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    assert [owner.email for owner in harness.owners.list_owners()] == [
        owner.email for owner in DEMO_OWNERS
    ]


def test_load_demo_data_saves_the_sample_assets() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    assert len(harness.assets.list_assets()) == EXPECTED_ASSET_COUNT


def test_load_demo_data_sets_github_token_expiry_relative_to_today() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    github_token = _asset_named(harness, GITHUB_DEPLOY_TOKEN_NAME)
    assert github_token.expiry_date == _expiry_on(harness, OVERDUE_BY_THREE_DAYS)


def test_load_demo_data_marks_the_github_token_overdue() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    overdue_names = [
        asset.name for asset in harness.assets.list_overdue_assets()
    ]
    assert GITHUB_DEPLOY_TOKEN_NAME in overdue_names


def test_load_demo_data_lists_the_overdue_sample_assets() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    assert len(harness.assets.list_overdue_assets()) == OVERDUE_ASSET_COUNT


def test_load_demo_data_lists_the_due_soon_sample_assets() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    assert len(harness.assets.list_due_soon_assets()) == DUE_SOON_ASSET_COUNT


def test_load_demo_data_leaves_evan_without_assets() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    evan = _owner_with_email(harness, EVAN_EMAIL)
    evan_assets = [
        asset
        for asset in harness.assets.list_assets()
        if asset.owner_id == evan.id
    ]
    assert evan_assets == EMPTY_ASSET_LIST


def test_load_demo_data_records_the_payment_gateway_old_expiry() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    history = _payment_gateway_history(harness)
    assert history.old_expiry_date == _expiry_on(
        harness, OVERDUE_BY_TWENTY_DAYS
    )


def test_load_demo_data_records_the_payment_gateway_new_expiry() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    history = _payment_gateway_history(harness)
    assert history.new_expiry_date == _expiry_on(harness, OK_IN_FORTY_DAYS)


def test_load_demo_data_records_the_payment_gateway_renewal_note() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    history = _payment_gateway_history(harness)
    assert history.note == PAYMENTS_REVIEW_NOTE


def test_load_demo_data_records_the_payment_gateway_renewed_on_today() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    history = _payment_gateway_history(harness)
    assert history.renewed_on == harness.today.isoformat()


def test_load_demo_data_updates_payment_gateway_expiry_after_renewal() -> None:
    harness = demo_seed_harness()

    harness.seed.load_demo_data()

    payment_secret = _asset_named(harness, PAYMENT_GATEWAY_SECRET_NAME)
    assert payment_secret.expiry_date == _expiry_on(harness, OK_IN_FORTY_DAYS)


def test_load_demo_data_returns_the_owner_count() -> None:
    harness = demo_seed_harness()

    result = harness.seed.load_demo_data()

    assert result.owner_count == EXPECTED_OWNER_COUNT


def test_load_demo_data_returns_the_asset_count() -> None:
    harness = demo_seed_harness()

    result = harness.seed.load_demo_data()

    assert result.asset_count == EXPECTED_ASSET_COUNT


def test_load_demo_data_returns_the_renewal_count() -> None:
    harness = demo_seed_harness()

    result = harness.seed.load_demo_data()

    assert result.renewal_count == EXPECTED_RENEWAL_COUNT


def test_load_demo_data_rejects_a_second_load() -> None:
    harness = demo_seed_harness()
    harness.seed.load_demo_data()

    with pytest.raises(DuplicateOwnerEmailError, match=ALICE_EMAIL):
        harness.seed.load_demo_data()


def _asset_named(harness: DemoSeedHarness, name: str) -> AssetView:
    matches = [
        asset for asset in harness.assets.list_assets() if asset.name == name
    ]
    return matches[0]


def _owner_with_email(harness: DemoSeedHarness, email: str) -> Owner:
    matches = [
        owner for owner in harness.owners.list_owners() if owner.email == email
    ]
    return matches[0]


def _payment_gateway_history(harness: DemoSeedHarness) -> Renewal:
    payment_secret = _asset_named(harness, PAYMENT_GATEWAY_SECRET_NAME)
    return harness.renewals.list_renewal_history(payment_secret.id)[0]


def _expiry_on(harness: DemoSeedHarness, offset_days: int) -> str:
    return (harness.today + timedelta(days=offset_days)).isoformat()
