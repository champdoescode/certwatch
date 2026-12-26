"""Console actions for owner management."""

from certwatch.domain.owner import Owner
from certwatch.service_wiring import AppServices
from certwatch.services import OwnerService

NAME_PROMPT = "Name: "
EMAIL_PROMPT = "Email: "
PASSWORD_PROMPT = "Password: "
NO_OWNERS_MESSAGE = "No owners yet."


def add_owner(services: AppServices) -> None:
    name = input(NAME_PROMPT)
    email = input(EMAIL_PROMPT)
    password = input(PASSWORD_PROMPT)
    owner = services.owners.add_owner(name, email)
    services.auth.add_owner_account(owner, password)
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
