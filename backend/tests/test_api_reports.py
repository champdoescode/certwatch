"""Checks for report HTTP routes."""

from dataclasses import asdict
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    ASSETS_PATH,
    OWNERS_PATH,
    REPORTS_ENVIRONMENT_PATH,
    REPORTS_OWNER_PATH,
    REPORTS_SUMMARY_PATH,
)
from certwatch.domain.asset_values import ENVIRONMENT_PROD, ENVIRONMENT_QA
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.services.asset_messages import ASSET_ENVIRONMENT_FIELD
from tests.api_fakes import api_client
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME

FIRST_OWNER_ID = 1
MISSING_OWNER_ID = 7
INVALID_ENVIRONMENT = "staging"
OK_EXPIRY_DATE = "2027-01-15"
OVERDUE_EXPIRY_DATE = "2026-12-21"
EMPTY_COUNT = 0
ONE_ASSET = 1


def test_summary_returns_zero_totals_when_no_assets_exist() -> None:
    client = api_client()

    response = client.get(REPORTS_SUMMARY_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["total_assets"] == EMPTY_COUNT
    assert response.json()["overdue_count"] == EMPTY_COUNT
    assert response.json()["due_soon_count"] == EMPTY_COUNT
    assert response.json()["ok_count"] == EMPTY_COUNT
    assert response.json()["counts_by_environment"] == []
    assert response.json()["counts_by_owner"] == []


def test_summary_counts_an_ok_asset() -> None:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH, json=asdict(valid_new_asset(expiry_date=OK_EXPIRY_DATE))
    )

    response = client.get(REPORTS_SUMMARY_PATH)

    assert response.json()["total_assets"] == ONE_ASSET
    assert response.json()["ok_count"] == ONE_ASSET
    assert response.json()["counts_by_owner"] == [
        {"label": DEFAULT_OWNER_NAME, "count": ONE_ASSET}
    ]


def test_owner_report_returns_that_owners_assets() -> None:
    client = _client_with_owner()
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    response = client.get(_owner_report_path(FIRST_OWNER_ID))

    assert response.status_code == HTTPStatus.OK
    assert response.json()[0]["owner_name"] == DEFAULT_OWNER_NAME


def test_owner_report_returns_not_found_for_a_missing_owner() -> None:
    client = api_client()

    response = client.get(_owner_report_path(MISSING_OWNER_ID))

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        OwnerNotFoundError(MISSING_OWNER_ID)
    )


def test_environment_report_returns_matching_assets() -> None:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH,
        json=asdict(valid_new_asset(environment=ENVIRONMENT_PROD)),
    )
    client.post(
        ASSETS_PATH,
        json=asdict(
            valid_new_asset(
                name="staging.internal TLS", environment=ENVIRONMENT_QA
            )
        ),
    )

    response = client.get(_environment_report_path(ENVIRONMENT_PROD))

    assert response.status_code == HTTPStatus.OK
    assert [asset["environment"] for asset in response.json()] == [
        ENVIRONMENT_PROD
    ]


def test_environment_report_rejects_an_unknown_environment() -> None:
    client = api_client()

    response = client.get(_environment_report_path(INVALID_ENVIRONMENT))

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert ASSET_ENVIRONMENT_FIELD in response.json()["detail"]


def _client_with_owner() -> TestClient:
    client = api_client()
    client.post(
        OWNERS_PATH,
        json={"name": DEFAULT_OWNER_NAME, "email": DEFAULT_OWNER_EMAIL},
    )
    return client


def _owner_report_path(owner_id: int) -> str:
    return REPORTS_OWNER_PATH.format(owner_id=owner_id)


def _environment_report_path(environment: str) -> str:
    return REPORTS_ENVIRONMENT_PATH.format(environment=environment)
