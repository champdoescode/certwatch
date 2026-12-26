"""Checks for project listing, scoping, and action summary."""

from dataclasses import asdict
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    ASSETS_PATH,
    PROJECT_ASSETS_PATH,
    PROJECTS_PATH,
    REPORTS_PROJECTS_PATH,
)
from certwatch.api.app import create_app
from certwatch.domain.asset_values import EXPIRY_STATUS_OVERDUE
from certwatch.domain.auth_errors import ACCESS_DENIED
from tests.api_fakes import api_client, app_services, login, seed_owner
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME
from tests.auth_fakes import TEST_OWNER_PASSWORD
from tests.project_fakes import DEFAULT_PROJECT_NAME

SECOND_OWNER_NAME = "Bob Security"
SECOND_OWNER_EMAIL = "bob@example.com"
SECOND_PROJECT_NAME = "CI CD"
OVERDUE_EXPIRY_DATE = "2026-12-21"
FIRST_PROJECT_ID = 1
SECOND_PROJECT_ID = 2


def test_owner_lists_only_their_projects() -> None:
    admin = api_client()
    seed_owner(admin, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL)
    seed_owner(admin, SECOND_OWNER_NAME, SECOND_OWNER_EMAIL)
    admin.post(
        PROJECTS_PATH,
        json={"name": DEFAULT_PROJECT_NAME, "owner_id": 1},
    )
    admin.post(
        PROJECTS_PATH,
        json={"name": SECOND_PROJECT_NAME, "owner_id": 2},
    )
    owner = TestClient(admin.app)
    login(owner, DEFAULT_OWNER_EMAIL, TEST_OWNER_PASSWORD)

    response = owner.get(PROJECTS_PATH)

    assert [project["name"] for project in response.json()] == [
        DEFAULT_PROJECT_NAME
    ]


def test_project_summary_counts_projects_that_need_action() -> None:
    client = api_client()
    seed_owner(client, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL)
    client.post(
        PROJECTS_PATH,
        json={"name": DEFAULT_PROJECT_NAME, "owner_id": 1},
    )
    client.post(
        ASSETS_PATH,
        json=asdict(valid_new_asset(expiry_date=OVERDUE_EXPIRY_DATE)),
    )

    response = client.get(REPORTS_PROJECTS_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["projects_needing_action"] == 1
    assert response.json()["overdue_project_count"] == 1
    assert response.json()["projects"][0]["action_status"] == EXPIRY_STATUS_OVERDUE


def test_project_assets_returns_only_that_project() -> None:
    client = api_client()
    seed_owner(client, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL)
    client.post(
        PROJECTS_PATH,
        json={"name": DEFAULT_PROJECT_NAME, "owner_id": 1},
    )
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    response = client.get(PROJECT_ASSETS_PATH.format(project_id=FIRST_PROJECT_ID))

    assert response.status_code == HTTPStatus.OK
    assert response.json()[0]["project_id"] == FIRST_PROJECT_ID


def test_owner_cannot_open_another_owners_project() -> None:
    admin = api_client()
    seed_owner(admin, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL)
    seed_owner(admin, SECOND_OWNER_NAME, SECOND_OWNER_EMAIL)
    admin.post(
        PROJECTS_PATH,
        json={"name": DEFAULT_PROJECT_NAME, "owner_id": 1},
    )
    admin.post(
        PROJECTS_PATH,
        json={"name": SECOND_PROJECT_NAME, "owner_id": 2},
    )
    owner = TestClient(admin.app)
    login(owner, DEFAULT_OWNER_EMAIL, TEST_OWNER_PASSWORD)

    response = owner.get(
        PROJECT_ASSETS_PATH.format(project_id=SECOND_PROJECT_ID)
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json()["detail"] == ACCESS_DENIED


def test_projects_require_a_login_token() -> None:
    client = TestClient(create_app(app_services()))

    response = client.get(PROJECTS_PATH)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
