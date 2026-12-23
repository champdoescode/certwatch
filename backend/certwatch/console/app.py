"""Interactive console for current CertWatch operations."""

from dataclasses import dataclass

from certwatch.config import load_settings
from certwatch.db import DatabaseConnectionError
from certwatch.domain.asset import Asset, NewAsset
from certwatch.domain.errors import (
    AssetValidationError,
    DuplicateOwnerEmailError,
    OwnerNotFoundError,
    OwnerValidationError,
)
from certwatch.domain.owner import Owner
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
EXIT = "4"
INVALID_CHOICE_MESSAGE = "Please choose 1, 2, 3, or 4."
OWNER_ID_ERROR = "Owner id must be a number."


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
    print(f"{EXIT}. Exit")


def _handle_choice(services: ConsoleServices, choice: str) -> None:
    try:
        _run_choice(services, choice)
    except (
        OwnerValidationError,
        DuplicateOwnerEmailError,
        OwnerNotFoundError,
        AssetValidationError,
        OwnerRepositoryError,
        AssetRepositoryError,
        DatabaseConnectionError,
    ) as error:
        print(f"Error: {error}")


def _run_choice(services: ConsoleServices, choice: str) -> None:
    if choice == ADD_OWNER:
        _add_owner(services.owners)
        return
    if choice == LIST_OWNERS:
        _list_owners(services.owners)
        return
    if choice == ADD_ASSET:
        _add_asset(services)
        return
    print(INVALID_CHOICE_MESSAGE)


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
    _print_owners(owners)


def _add_asset(services: ConsoleServices) -> None:
    owners = services.owners.list_owners()
    if not owners:
        print("Add an owner before adding an asset.")
        return
    print("Owners:")
    _print_owners(owners)
    asset = services.assets.add_asset(_read_new_asset())
    _print_saved_asset(asset)


def _read_new_asset() -> NewAsset:
    return NewAsset(
        name=input("Name: "),
        asset_type=input("Type (certificate / api_token / client_secret): "),
        environment=input("Environment (dev / qa / prod): "),
        expiry_date=input("Expiry date (YYYY-MM-DD): "),
        owner_id=_read_owner_id(),
        service_name=input("Service name: "),
        notes=input("Notes (optional): "),
    )


def _read_owner_id() -> int:
    raw_owner_id = input("Owner id: ").strip()
    try:
        return int(raw_owner_id)
    except ValueError as error:
        raise AssetValidationError(OWNER_ID_ERROR) from error


def _print_owners(owners: list[Owner]) -> None:
    for owner in owners:
        _print_owner(owner)


def _print_owner(owner: Owner) -> None:
    print(f"{owner.id}. {owner.name} <{owner.email}>")


def _print_saved_asset(asset: Asset) -> None:
    print(
        f"Saved asset #{asset.id}: {asset.name} "
        f"[{asset.asset_type}, {asset.environment}]"
    )
