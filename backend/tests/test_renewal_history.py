"""Checks for listing renewal history."""

import pytest

from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.renewal import RenewalRequest
from tests.asset_builders import DEFAULT_EXPIRY_DATE, valid_new_asset
from tests.asset_fakes import TEST_TODAY
from tests.renewal_fakes import RenewalHarness, harness_with_asset

MISSING_ASSET_ID = 9
FIRST_NEW_EXPIRY_DATE = "2027-06-01"
SECOND_NEW_EXPIRY_DATE = "2027-12-01"
FIRST_NOTE = "rotated after audit"
SECOND_NOTE = "rotated again"
SECOND_ASSET_NAME = "staging.internal TLS"
RENEWED_ON = TEST_TODAY.isoformat()


def test_list_renewal_history_returns_empty_when_asset_was_never_renewed() -> None:
    harness = harness_with_asset()

    history = harness.service.list_renewal_history(harness.asset.id)

    assert history == []


def test_list_renewal_history_includes_the_old_expiry_date() -> None:
    harness = _harness_after_first_renewal()

    history = harness.service.list_renewal_history(harness.asset.id)

    assert history[0].old_expiry_date == DEFAULT_EXPIRY_DATE


def test_list_renewal_history_includes_the_new_expiry_date() -> None:
    harness = _harness_after_first_renewal()

    history = harness.service.list_renewal_history(harness.asset.id)

    assert history[0].new_expiry_date == FIRST_NEW_EXPIRY_DATE


def test_list_renewal_history_includes_renewed_on() -> None:
    harness = _harness_after_first_renewal()

    history = harness.service.list_renewal_history(harness.asset.id)

    assert history[0].renewed_on == RENEWED_ON


def test_list_renewal_history_includes_the_note() -> None:
    harness = harness_with_asset()
    harness.service.renew_asset(
        _renewal_request(harness.asset.id, FIRST_NEW_EXPIRY_DATE, FIRST_NOTE)
    )

    history = harness.service.list_renewal_history(harness.asset.id)

    assert history[0].note == FIRST_NOTE


def test_list_renewal_history_keeps_oldest_first_order() -> None:
    harness = harness_with_asset()
    harness.service.renew_asset(_renewal_request(harness.asset.id, FIRST_NEW_EXPIRY_DATE))
    harness.service.renew_asset(_renewal_request(harness.asset.id, SECOND_NEW_EXPIRY_DATE))

    history = harness.service.list_renewal_history(harness.asset.id)

    assert [row.new_expiry_date for row in history] == [
        FIRST_NEW_EXPIRY_DATE,
        SECOND_NEW_EXPIRY_DATE,
    ]


def test_list_renewal_history_rejects_a_missing_asset() -> None:
    harness = harness_with_asset()

    with pytest.raises(AssetNotFoundError, match="Asset not found"):
        harness.service.list_renewal_history(MISSING_ASSET_ID)


def test_list_renewal_history_stays_on_the_renewed_asset() -> None:
    harness = harness_with_asset()
    other_asset = harness.assets.add(valid_new_asset(name=SECOND_ASSET_NAME))
    harness.service.renew_asset(_renewal_request(harness.asset.id, FIRST_NEW_EXPIRY_DATE))

    history = harness.service.list_renewal_history(other_asset.id)

    assert history == []


def _harness_after_first_renewal() -> RenewalHarness:
    harness = harness_with_asset()
    harness.service.renew_asset(
        _renewal_request(harness.asset.id, FIRST_NEW_EXPIRY_DATE)
    )
    return harness


def _renewal_request(
    asset_id: int, new_expiry_date: str, note: str = SECOND_NOTE
) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset_id,
        new_expiry_date=new_expiry_date,
        note=note,
    )
