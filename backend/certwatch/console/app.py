"""Interactive console for current CertWatch operations."""

from dataclasses import dataclass

from certwatch.config import load_settings
from certwatch.console.asset_actions import (
    add_asset,
    list_assets,
    update_asset,
    view_asset,
)
from certwatch.console.owner_actions import add_owner, list_owners
from certwatch.db import DatabaseConnectionError
from certwatch.domain.errors import (
    AssetNotFoundError,
    AssetValidationError,
    DuplicateOwnerEmailError,
    OwnerNotFoundError,
    OwnerValidationError,
)
from certwatch.repositories import (
    AssetRepositoryError,
    OwnerRepositoryError,
    PostgresAssetRepository,
    PostgresOwnerRepository,
)
from certwatch.services import AssetService, OwnerService

ADD_OWNER = "1"
LIST_OWNERS = "2"
ADD_ASSET = "3"
LIST_ASSETS = "4"
VIEW_ASSET = "5"
UPDATE_ASSET = "6"
EXIT = "7"
INVALID_CHOICE_MESSAGE = "Please choose 1, 2, 3, 4, 5, 6, or 7."


@dataclass(frozen=True)
class ConsoleServices:
    owners: OwnerService
    assets: AssetService


def run_console() -> None:
    services = _build_services()
    print("CertWatch")
    while True:
        _print_menu()
        choice = input("Choose an option: ").strip()
        if choice == EXIT:
            print("Goodbye.")
            return
        _handle_choice(services, choice)


def _build_services() -> ConsoleServices:
    settings = load_settings()
    owner_repository = PostgresOwnerRepository(settings)
    return ConsoleServices(
        owners=OwnerService(owner_repository),
        assets=AssetService(
            PostgresAssetRepository(settings),
            owner_repository,
        ),
    )


def _print_menu() -> None:
    print()
    print(f"{ADD_OWNER}. Add Owner")
    print(f"{LIST_OWNERS}. List Owners")
    print(f"{ADD_ASSET}. Add Asset")
    print(f"{LIST_ASSETS}. List Assets")
    print(f"{VIEW_ASSET}. View Asset")
    print(f"{UPDATE_ASSET}. Update Asset")
    print(f"{EXIT}. Exit")


def _handle_choice(services: ConsoleServices, choice: str) -> None:
    try:
        _run_choice(services, choice)
    except (
        OwnerValidationError,
        DuplicateOwnerEmailError,
        OwnerNotFoundError,
        AssetValidationError,
        AssetNotFoundError,
        OwnerRepositoryError,
        AssetRepositoryError,
        DatabaseConnectionError,
    ) as error:
        print(f"Error: {error}")


def _run_choice(services: ConsoleServices, choice: str) -> None:
    if choice == ADD_OWNER:
        add_owner(services.owners)
        return
    if choice == LIST_OWNERS:
        list_owners(services.owners)
        return
    if choice == ADD_ASSET:
        add_asset(services.owners, services.assets)
        return
    if choice == LIST_ASSETS:
        list_assets(services.assets)
        return
    if choice == VIEW_ASSET:
        view_asset(services.assets)
        return
    if choice == UPDATE_ASSET:
        update_asset(services.owners, services.assets)
        return
    print(INVALID_CHOICE_MESSAGE)
