"""Console actions for owner management."""

from certwatch.domain.owner import Owner
from certwatch.services import OwnerService


def add_owner(service: OwnerService) -> None:
    name = input("Name: ")
    email = input("Email: ")
    owner = service.add_owner(name, email)
    print(f"Saved owner #{owner.id}: {owner.name} <{owner.email}>")


def list_owners(service: OwnerService) -> None:
    owners = service.list_owners()
    if not owners:
        print("No owners yet.")
        return
    print_owners(owners)


def print_owners(owners: list[Owner]) -> None:
    for owner in owners:
        print_owner(owner)


def print_owner(owner: Owner) -> None:
    print(f"{owner.id}. {owner.name} <{owner.email}>")
