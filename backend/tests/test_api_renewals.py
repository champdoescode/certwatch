"""Checks for renewal HTTP routes."""

from dataclasses import asdict
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    ASSET_RENEWALS_PATH,
    ASSETS_PATH,
    OWNERS_PATH,
)
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.services.renewal_messages import NEW_EXPIRY_MUST_BE_LATER
from tests.api_fakes import api_client
from tests.asset_builders import DEFAULT_EXPIRY_DATE, valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME, TEST_TODAY

FIRST_ASSET_ID = 1
MISSING_ASSET_ID = 9
LATER_EXPIRY_DATE = "2027-06-01"
SAME_EXPIRY_DATE = DEFAULT_EXPIRY_DATE
RENEWAL_NOTE = "rotated after audit"
PADDED_NOTE = "  rotated after audit  "
RENEWED_ON = TEST_TODAY.isoformat()
FIRST_RENEWAL_ID = 1


def test_renew_asset_returns_the_recorded_renewal() -> None:
    client = _client_with_asset()

    response = client.post(
        _renewals_path(FIRST_ASSET_ID),
        json={"new_expiry_date": LATER_EXPIRY_DATE, "note": RENEWAL_NOTE},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        "id": FIRST_RENEWAL_ID,
        "asset_id": FIRST_ASSET_ID,
        "old_expiry_date": DEFAULT_EXPIRY_DATE,
        "new_expiry_date": LATER_EXPIRY_DATE,
        "renewed_on": RENEWED_ON,
        "note": RENEWAL_NOTE,
    }


def test_renew_asset_trims_the_optional_note() -> None:
    client = _client_with_asset()

    response = client.post(
        _renewals_path(FIRST_ASSET_ID),
        json={"new_expiry_date": LATER_EXPIRY_DATE, "note": PADDED_NOTE},
    )

    assert response.json()["note"] == RENEWAL_NOTE


def test_renew_asset_rejects_an_expiry_that_is_not_later() -> None:
    client = _client_with_asset()

    response = client.post(
        _renewals_path(FIRST_ASSET_ID),
        json={"new_expiry_date": SAME_EXPIRY_DATE, "note": ""},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json()["detail"] == NEW_EXPIRY_MUST_BE_LATER


def test_renew_asset_returns_not_found_for_a_missing_asset() -> None:
    client = api_client()

    response = client.post(
        _renewals_path(MISSING_ASSET_ID),
        json={"new_expiry_date": LATER_EXPIRY_DATE, "note": ""},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        AssetNotFoundError(MISSING_ASSET_ID)
    )


def test_renewal_history_returns_an_empty_list() -> None:
    client = _client_with_asset()

    response = client.get(_renewals_path(FIRST_ASSET_ID))

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


def test_renewal_history_returns_the_recorded_renewal() -> None:
    client = _client_with_asset()
    client.post(
        _renewals_path(FIRST_ASSET_ID),
        json={"new_expiry_date": LATER_EXPIRY_DATE, "note": RENEWAL_NOTE},
    )

    response = client.get(_renewals_path(FIRST_ASSET_ID))

    assert response.json()[0]["new_expiry_date"] == LATER_EXPIRY_DATE
    assert response.json()[0]["old_expiry_date"] == DEFAULT_EXPIRY_DATE


def test_renewal_history_returns_not_found_for_a_missing_asset() -> None:
    client = api_client()

    response = client.get(_renewals_path(MISSING_ASSET_ID))

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        AssetNotFoundError(MISSING_ASSET_ID)
    )


def _client_with_asset() -> TestClient:
    client = api_client()
    client.post(
        OWNERS_PATH,
        json={"name": DEFAULT_OWNER_NAME, "email": DEFAULT_OWNER_EMAIL},
    )
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))
    return client


def _renewals_path(asset_id: int) -> str:
    return ASSET_RENEWALS_PATH.format(asset_id=asset_id)
