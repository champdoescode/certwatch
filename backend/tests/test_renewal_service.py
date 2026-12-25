"""Checks for asset renewal rules."""

import pytest

from certwatch.domain.asset_errors import AssetNotFoundError, AssetValidationError
from certwatch.domain.renewal import RenewalRequest
from certwatch.domain.renewal_errors import RenewalValidationError
from tests.asset_fakes import TEST_TODAY
from tests.renewal_fakes import RenewalHarness, harness_with_asset

MISSING_ASSET_ID = 9
LATER_EXPIRY_DATE = "2027-06-01"
SAME_EXPIRY_DATE = "2027-01-15"
EARLIER_EXPIRY_DATE = "2027-01-01"
INVALID_EXPIRY_DATE = "15-01-2027"
RENEWED_ON = TEST_TODAY.isoformat()
PADDED_NOTE = "  rotated after audit  "
TRIMMED_NOTE = "rotated after audit"


def test_renew_asset_updates_the_current_expiry_date() -> None:
    harness = harness_with_asset()

    updated = harness.service.renew_asset(_renewal_request(harness))

    assert updated.expiry_date == LATER_EXPIRY_DATE


def test_renew_asset_stores_the_old_and_new_expiry_dates() -> None:
    harness = harness_with_asset()

    harness.service.renew_asset(_renewal_request(harness))

    recorded = harness.writer.recorded_renewals[0]
    assert recorded.old_expiry_date == SAME_EXPIRY_DATE
    assert recorded.new_expiry_date == LATER_EXPIRY_DATE


def test_renew_asset_records_renewed_on_from_today() -> None:
    harness = harness_with_asset()

    harness.service.renew_asset(_renewal_request(harness))

    assert harness.writer.recorded_renewals[0].renewed_on == RENEWED_ON


def test_renew_asset_trims_the_optional_note() -> None:
    harness = harness_with_asset()

    harness.service.renew_asset(
        _renewal_request(harness, note=PADDED_NOTE)
    )

    assert harness.writer.recorded_renewals[0].note == TRIMMED_NOTE


def test_renew_asset_accepts_an_empty_note() -> None:
    harness = harness_with_asset()

    harness.service.renew_asset(_renewal_request(harness, note="   "))

    assert harness.writer.recorded_renewals[0].note == ""


def test_renew_asset_rejects_a_missing_asset() -> None:
    harness = harness_with_asset()

    with pytest.raises(AssetNotFoundError, match="Asset not found"):
        harness.service.renew_asset(
            RenewalRequest(
                asset_id=MISSING_ASSET_ID,
                new_expiry_date=LATER_EXPIRY_DATE,
            )
        )


def test_renew_asset_rejects_an_invalid_expiry_date() -> None:
    harness = harness_with_asset()

    with pytest.raises(AssetValidationError, match="YYYY-MM-DD"):
        harness.service.renew_asset(
            _renewal_request(harness, new_expiry_date=INVALID_EXPIRY_DATE)
        )


def test_renew_asset_rejects_the_same_expiry_date() -> None:
    harness = harness_with_asset()

    with pytest.raises(RenewalValidationError, match="later than"):
        harness.service.renew_asset(
            _renewal_request(harness, new_expiry_date=SAME_EXPIRY_DATE)
        )


def test_renew_asset_rejects_an_earlier_expiry_date() -> None:
    harness = harness_with_asset()

    with pytest.raises(RenewalValidationError, match="later than"):
        harness.service.renew_asset(
            _renewal_request(harness, new_expiry_date=EARLIER_EXPIRY_DATE)
        )


def test_rejected_renewal_leaves_the_asset_expiry_unchanged() -> None:
    harness = harness_with_asset()

    with pytest.raises(RenewalValidationError):
        harness.service.renew_asset(
            _renewal_request(harness, new_expiry_date=EARLIER_EXPIRY_DATE)
        )

    assert harness.assets.get_by_id(harness.asset.id).expiry_date == SAME_EXPIRY_DATE


def test_rejected_renewal_writes_no_history() -> None:
    harness = harness_with_asset()

    with pytest.raises(RenewalValidationError):
        harness.service.renew_asset(
            _renewal_request(harness, new_expiry_date=EARLIER_EXPIRY_DATE)
        )

    assert harness.writer.recorded_renewals == []


def _renewal_request(
    harness: RenewalHarness,
    new_expiry_date: str = LATER_EXPIRY_DATE,
    note: str = "",
) -> RenewalRequest:
    return RenewalRequest(
        asset_id=harness.asset.id,
        new_expiry_date=new_expiry_date,
        note=note,
    )
