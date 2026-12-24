"""Console actions for owner management."""

from certwatch.domain.owner import Owner
from certwatch.services import OwnerService

NAME_PROMPT = "Name: "
EMAIL_PROMPT = "Email: "
NO_OWNERS_MESSAGE = "No owners yet."


def add_owner(service: OwnerService) -> None:
    name = input(NAME_PROMPT)
    email = input(EMAIL_PROMPT)
    owner = service.add_owner(name, email)
    print(f"Saved owner #{owner.id}: {owner.name} <{owner.email}>")


def list_owners(service: OwnerService) -> None:
    owners = service.list_owners()
    if not owners:
        print(NO_OWNERS_MESSAGE)
        return
    print_owners(owners)


def print_owners(owners: list[Owner]) -> None:
    for owner in owners:
        print_owner(owner)


def print_owner(owner: Owner) -> None:
    print(f"{owner.id}. {owner.name} <{owner.email}>")
