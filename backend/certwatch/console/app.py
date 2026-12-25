"""Interactive console for current CertWatch operations."""

from collections.abc import Callable

from certwatch.console.asset_actions import (
    add_asset,
    list_assets,
    list_due_soon_assets,
    list_overdue_assets,
    update_asset,
    view_asset,
)
from certwatch.console.demo_seed_actions import load_demo_data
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
    LOAD_DEMO_DATA,
    LOAD_DEMO_DATA_LABEL,
    MENU_CHOICES,
    REASSIGN_OWNER,
    REASSIGN_OWNER_LABEL,
    RENEW_ASSET,
    RENEW_ASSET_LABEL,
    REPORT_BY_ENVIRONMENT,
    REPORT_BY_ENVIRONMENT_LABEL,
    REPORT_BY_OWNER,
    REPORT_BY_OWNER_LABEL,
    SUMMARY_REPORT,
    SUMMARY_REPORT_LABEL,
    UPDATE_ASSET,
    UPDATE_ASSET_LABEL,
    VIEW_ASSET,
    VIEW_ASSET_LABEL,
    VIEW_DUE_SOON,
    VIEW_DUE_SOON_LABEL,
    VIEW_OVERDUE,
    VIEW_OVERDUE_LABEL,
    VIEW_RENEWAL_HISTORY,
    VIEW_RENEWAL_HISTORY_LABEL,
)
from certwatch.console.owner_actions import add_owner, list_owners
from certwatch.console.reassignment_actions import reassign_owner
from certwatch.console.renewal_actions import renew_asset, view_renewal_history
from certwatch.console.report_actions import (
    show_report_by_environment,
    show_report_by_owner,
    show_summary_report,
)
from certwatch.console.service_wiring import ConsoleServices, build_console_services
from certwatch.errors import CertWatchError


def run_console() -> None:
    try:
        _run_console_loop()
    except CertWatchError as error:
        print(f"{ERROR_PREFIX}{error}")


def _run_console_loop() -> None:
    services = build_console_services()
    print(APP_TITLE)
    while True:
        _print_menu()
        choice = input(CHOOSE_OPTION_PROMPT).strip()
        if choice == EXIT:
            print(GOODBYE_MESSAGE)
            return
        _handle_choice(services, choice)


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
    print(f"{RENEW_ASSET}. {RENEW_ASSET_LABEL}")
    print(f"{VIEW_RENEWAL_HISTORY}. {VIEW_RENEWAL_HISTORY_LABEL}")
    print(f"{REASSIGN_OWNER}. {REASSIGN_OWNER_LABEL}")
    print(f"{SUMMARY_REPORT}. {SUMMARY_REPORT_LABEL}")
    print(f"{REPORT_BY_OWNER}. {REPORT_BY_OWNER_LABEL}")
    print(f"{REPORT_BY_ENVIRONMENT}. {REPORT_BY_ENVIRONMENT_LABEL}")
    print(f"{LOAD_DEMO_DATA}. {LOAD_DEMO_DATA_LABEL}")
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
        RENEW_ASSET: _renew_asset,
        VIEW_RENEWAL_HISTORY: _view_renewal_history,
        REASSIGN_OWNER: _reassign_owner,
        SUMMARY_REPORT: _show_summary_report,
        REPORT_BY_OWNER: _show_report_by_owner,
        REPORT_BY_ENVIRONMENT: _show_report_by_environment,
        LOAD_DEMO_DATA: _load_demo_data,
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


def _renew_asset(services: ConsoleServices) -> None:
    renew_asset(services.assets, services.renewals)


def _view_renewal_history(services: ConsoleServices) -> None:
    view_renewal_history(services.assets, services.renewals)


def _reassign_owner(services: ConsoleServices) -> None:
    reassign_owner(services.owners, services.assets)


def _show_summary_report(services: ConsoleServices) -> None:
    show_summary_report(services.reports)


def _show_report_by_owner(services: ConsoleServices) -> None:
    show_report_by_owner(services.owners, services.reports)


def _show_report_by_environment(services: ConsoleServices) -> None:
    show_report_by_environment(services.reports)


def _load_demo_data(services: ConsoleServices) -> None:
    load_demo_data(services.demo_seed)


def _invalid_choice_message() -> str:
    numbered_choices = ", ".join(MENU_CHOICES[:-1])
    return f"Please choose {numbered_choices}, or {EXIT}."
