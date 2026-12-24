"""Interactive console for current CertWatch operations."""

from collections.abc import Callable
from dataclasses import dataclass

from certwatch.clock import SystemClock
from certwatch.config import load_settings
from certwatch.console.asset_actions import (
    add_asset,
    list_assets,
    list_due_soon_assets,
    list_overdue_assets,
    update_asset,
    view_asset,
)
from certwatch.console.menu import (
    ADD_ASSET,
    ADD_ASSET_LABEL,
    ADD_OWNER,
    ADD_OWNER_LABEL,
    APP_TITLE,
    CHOOSE_OPTION_PROMPT,
    ERROR_PREFIX,
    EXIT,
    EXIT_LABEL,
    GOODBYE_MESSAGE,
    LIST_ASSETS,
    LIST_ASSETS_LABEL,
    LIST_OWNERS,
    LIST_OWNERS_LABEL,
    MENU_CHOICES,
    UPDATE_ASSET,
    UPDATE_ASSET_LABEL,
    VIEW_ASSET,
    VIEW_ASSET_LABEL,
    VIEW_DUE_SOON,
    VIEW_DUE_SOON_LABEL,
    VIEW_OVERDUE,
    VIEW_OVERDUE_LABEL,
)
from certwatch.console.owner_actions import add_owner, list_owners
from certwatch.errors import CertWatchError
from certwatch.policies import DefaultExpiryPolicy
from certwatch.repositories import PostgresAssetRepository, PostgresOwnerRepository
from certwatch.services import AssetService, ExpiryClassifier, OwnerService


@dataclass(frozen=True)
class ConsoleServices:
    owners: OwnerService
    assets: AssetService


def run_console() -> None:
    try:
        _run_console_loop()
    except CertWatchError as error:
        print(f"{ERROR_PREFIX}{error}")


def _run_console_loop() -> None:
    services = _build_services()
    print(APP_TITLE)
    while True:
        _print_menu()
        choice = input(CHOOSE_OPTION_PROMPT).strip()
        if choice == EXIT:
            print(GOODBYE_MESSAGE)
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
            ExpiryClassifier(
                DefaultExpiryPolicy(settings.due_soon_days),
                SystemClock(),
            ),
        ),
    )


def _print_menu() -> None:
    print()
    print(f"{ADD_OWNER}. {ADD_OWNER_LABEL}")
    print(f"{LIST_OWNERS}. {LIST_OWNERS_LABEL}")
    print(f"{ADD_ASSET}. {ADD_ASSET_LABEL}")
    print(f"{LIST_ASSETS}. {LIST_ASSETS_LABEL}")
    print(f"{VIEW_ASSET}. {VIEW_ASSET_LABEL}")
    print(f"{UPDATE_ASSET}. {UPDATE_ASSET_LABEL}")
    print(f"{VIEW_DUE_SOON}. {VIEW_DUE_SOON_LABEL}")
    print(f"{VIEW_OVERDUE}. {VIEW_OVERDUE_LABEL}")
    print(f"{EXIT}. {EXIT_LABEL}")


def _handle_choice(services: ConsoleServices, choice: str) -> None:
    try:
        _run_choice(services, choice)
    except CertWatchError as error:
        print(f"{ERROR_PREFIX}{error}")


def _run_choice(services: ConsoleServices, choice: str) -> None:
    action = _menu_actions().get(choice)
    if action is None:
        print(_invalid_choice_message())
        return
    action(services)


def _menu_actions() -> dict[str, Callable[[ConsoleServices], None]]:
    return {
        ADD_OWNER: _add_owner,
        LIST_OWNERS: _list_owners,
        ADD_ASSET: _add_asset,
        LIST_ASSETS: _list_assets,
        VIEW_ASSET: _view_asset,
        UPDATE_ASSET: _update_asset,
        VIEW_DUE_SOON: _list_due_soon_assets,
        VIEW_OVERDUE: _list_overdue_assets,
    }


def _add_owner(services: ConsoleServices) -> None:
    add_owner(services.owners)


def _list_owners(services: ConsoleServices) -> None:
    list_owners(services.owners)


def _add_asset(services: ConsoleServices) -> None:
    add_asset(services.owners, services.assets)


def _list_assets(services: ConsoleServices) -> None:
    list_assets(services.assets)


def _view_asset(services: ConsoleServices) -> None:
    view_asset(services.assets)


def _update_asset(services: ConsoleServices) -> None:
    update_asset(services.owners, services.assets)


def _list_due_soon_assets(services: ConsoleServices) -> None:
    list_due_soon_assets(services.assets)


def _list_overdue_assets(services: ConsoleServices) -> None:
    list_overdue_assets(services.assets)


def _invalid_choice_message() -> str:
    numbered_choices = ", ".join(MENU_CHOICES[:-1])
    return f"Please choose {numbered_choices}, or {EXIT}."
