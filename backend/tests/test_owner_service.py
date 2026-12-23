"""Checks for owner add and list rules."""

import pytest

from certwatch.domain.errors import DuplicateOwnerEmailError, OwnerValidationError
from certwatch.domain.owner import Owner
from certwatch.services.owner_service import OwnerService


class InMemoryOwnerRepository:
    def __init__(self) -> None:
        self._owners: list[Owner] = []
        self._next_id = 1

    def add(self, name: str, email: str) -> Owner:
        owner = Owner(id=self._next_id, name=name, email=email)
        self._owners.append(owner)
        self._next_id += 1
        return owner

    def list_all(self) -> list[Owner]:
        return list(self._owners)

    def email_exists(self, email: str) -> bool:
        return any(owner.email == email for owner in self._owners)


def test_add_owner_saves_trimmed_name_and_normalized_email() -> None:
    service = OwnerService(InMemoryOwnerRepository())

    owner = service.add_owner("  Alice Platform  ", "Alice@Example.COM")

    assert owner.name == "Alice Platform"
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
