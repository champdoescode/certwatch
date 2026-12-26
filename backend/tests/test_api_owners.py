"""Checks for owner HTTP routes."""

from http import HTTPStatus

from certwatch.api.api_messages import OWNERS_PATH
from certwatch.domain.owner_errors import DuplicateOwnerEmailError
from certwatch.services.owner_service import EMPTY_OWNER_NAME
from tests.api_fakes import api_client
from tests.auth_fakes import TEST_OWNER_PASSWORD

OWNER_NAME = "Alice Platform"
OWNER_EMAIL = "alice@example.com"
PADDED_OWNER_NAME = "  Alice Platform  "
MIXED_CASE_EMAIL = "Alice@Example.COM"
SECOND_OWNER_NAME = "Bob Security"
SECOND_OWNER_EMAIL = "bob@example.com"
FIRST_OWNER_ID = 1


def test_add_owner_returns_the_saved_owner() -> None:
    client = api_client()

    response = client.post(
        OWNERS_PATH, json={"name": OWNER_NAME, "email": OWNER_EMAIL, "password": TEST_OWNER_PASSWORD}
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        "id": FIRST_OWNER_ID,
        "name": OWNER_NAME,
        "email": OWNER_EMAIL,
    }


def test_add_owner_uses_service_name_and_email_rules() -> None:
    client = api_client()

    response = client.post(
        OWNERS_PATH,
        json={
            "name": PADDED_OWNER_NAME,
            "email": MIXED_CASE_EMAIL,
            "password": TEST_OWNER_PASSWORD,
        },
    )

    assert response.json()["name"] == OWNER_NAME
    assert response.json()["email"] == OWNER_EMAIL


def test_add_owner_rejects_an_empty_name() -> None:
    client = api_client()

    response = client.post(
        OWNERS_PATH,
        json={"name": "   ", "email": OWNER_EMAIL, "password": TEST_OWNER_PASSWORD},
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json()["detail"] == EMPTY_OWNER_NAME


def test_add_owner_rejects_a_duplicate_email() -> None:
    client = api_client()
    client.post(OWNERS_PATH, json={"name": OWNER_NAME, "email": OWNER_EMAIL, "password": TEST_OWNER_PASSWORD})

    response = client.post(
        OWNERS_PATH,
        json={
            "name": SECOND_OWNER_NAME,
            "email": OWNER_EMAIL,
            "password": TEST_OWNER_PASSWORD,
        },
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["detail"] == str(
        DuplicateOwnerEmailError(OWNER_EMAIL)
    )


def test_list_owners_returns_an_empty_list() -> None:
    client = api_client()

    response = client.get(OWNERS_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


def test_list_owners_returns_saved_owners() -> None:
    client = api_client()
    client.post(OWNERS_PATH, json={"name": OWNER_NAME, "email": OWNER_EMAIL, "password": TEST_OWNER_PASSWORD})
    client.post(
        OWNERS_PATH,
        json={
            "name": SECOND_OWNER_NAME,
            "email": SECOND_OWNER_EMAIL,
            "password": TEST_OWNER_PASSWORD,
        },
    )

    response = client.get(OWNERS_PATH)

    assert [owner["email"] for owner in response.json()] == [
        OWNER_EMAIL,
        SECOND_OWNER_EMAIL,
    ]
