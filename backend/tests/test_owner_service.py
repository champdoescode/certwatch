"""Checks for owner add and list rules."""

import pytest

from certwatch.domain.owner_errors import DuplicateOwnerEmailError, OwnerValidationError
from certwatch.services.owner_service import OwnerService
from tests.owner_fakes import InMemoryOwnerRepository


def test_add_owner_trims_name() -> None:
    service = OwnerService(InMemoryOwnerRepository())

    owner = service.add_owner("  Alice Platform  ", "alice@example.com")

    assert owner.name == "Alice Platform"


def test_add_owner_normalizes_email() -> None:
    service = OwnerService(InMemoryOwnerRepository())

    owner = service.add_owner("Alice Platform", "Alice@Example.COM")

    assert owner.email == "alice@example.com"


def test_add_owner_rejects_empty_name() -> None:
    service = OwnerService(InMemoryOwnerRepository())

    with pytest.raises(OwnerValidationError, match="name"):
        service.add_owner("   ", "alice@example.com")


def test_add_owner_rejects_invalid_email() -> None:
    service = OwnerService(InMemoryOwnerRepository())

    with pytest.raises(OwnerValidationError, match="email"):
        service.add_owner("Alice Platform", "not-an-email")


def test_add_owner_rejects_duplicate_email() -> None:
    service = OwnerService(InMemoryOwnerRepository())
    service.add_owner("Alice Platform", "alice@example.com")

    with pytest.raises(DuplicateOwnerEmailError, match="alice@example.com"):
        service.add_owner("Alice Again", "ALICE@example.com")


def test_list_owners_returns_saved_owners() -> None:
    service = OwnerService(InMemoryOwnerRepository())
    service.add_owner("Alice Platform", "alice@example.com")
    service.add_owner("Bob Security", "bob@example.com")

    owners = service.list_owners()

    assert [owner.email for owner in owners] == [
        "alice@example.com",
        "bob@example.com",
    ]
