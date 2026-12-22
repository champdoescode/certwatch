"""Interactive console for current CertWatch operations."""

from certwatch.config import load_settings
from certwatch.db import DatabaseConnectionError
from certwatch.domain.errors import DuplicateOwnerEmailError, OwnerValidationError
from certwatch.domain.owner import Owner
from certwatch.repositories import OwnerRepositoryError, PostgresOwnerRepository
from certwatch.services import OwnerService

ADD_OWNER = "1"
LIST_OWNERS = "2"
EXIT = "3"


def run_console() -> None:
    service = _build_owner_service()
    print("CertWatch")
    while True:
        _print_menu()
        choice = input("Choose an option: ").strip()
        if choice == EXIT:
            print("Goodbye.")
            return
        _handle_choice(service, choice)


def _build_owner_service() -> OwnerService:
    settings = load_settings()
    return OwnerService(PostgresOwnerRepository(settings))


def _print_menu() -> None:
    print()
    print(f"{ADD_OWNER}. Add Owner")
    print(f"{LIST_OWNERS}. List Owners")
    print(f"{EXIT}. Exit")


def _handle_choice(service: OwnerService, choice: str) -> None:
    try:
        _run_choice(service, choice)
    except (
        OwnerValidationError,
        DuplicateOwnerEmailError,
        OwnerRepositoryError,
        DatabaseConnectionError,
    ) as error:
        print(f"Error: {error}")


def _run_choice(service: OwnerService, choice: str) -> None:
    if choice == ADD_OWNER:
        _add_owner(service)
        return
    if choice == LIST_OWNERS:
        _list_owners(service)
        return
    print("Please choose 1, 2, or 3.")


def _add_owner(service: OwnerService) -> None:
    name = input("Name: ")
    email = input("Email: ")
    owner = service.add_owner(name, email)
    print(f"Saved owner #{owner.id}: {owner.name} <{owner.email}>")


def _list_owners(service: OwnerService) -> None:
    owners = service.list_owners()
    if not owners:
        print("No owners yet.")
        return
    for owner in owners:
        _print_owner(owner)


def _print_owner(owner: Owner) -> None:
    print(f"{owner.id}. {owner.name} <{owner.email}>")
