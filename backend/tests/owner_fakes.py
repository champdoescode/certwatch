"""In-memory fakes for owner lookups and owner storage."""

from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import OwnerNotFoundError


class InMemoryOwnerLookup:
    def __init__(self) -> None:
        self._owners: dict[int, Owner] = {}

    def add(self, owner: Owner) -> None:
        self._owners[owner.id] = owner

    def get_by_id(self, owner_id: int) -> Owner:
        owner = self._owners.get(owner_id)
        if owner is None:
            raise OwnerNotFoundError(owner_id)
        return owner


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
        return sorted(self._owners, key=_owner_list_order)

    def email_exists(self, email: str) -> bool:
        return any(owner.email == email for owner in self._owners)

    def get_by_id(self, owner_id: int) -> Owner:
        for owner in self._owners:
            if owner.id == owner_id:
                return owner
        raise OwnerNotFoundError(owner_id)


def _owner_list_order(owner: Owner) -> tuple[str, int]:
    return (owner.name, owner.id)
