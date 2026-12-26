"""Console actions for asset registration, listing, detail, and update."""

from certwatch.console.asset_display import (
    print_asset_detail,
    print_asset_summaries,
    print_listed_assets,
)
from certwatch.console.asset_messages import (
    ADD_NAME_PROMPT,
    ADD_NOTES_PROMPT,
    ADD_SERVICE_PROMPT,
    ASSET_TYPE_PROMPT,
    ASSETS_HEADING,
    ENVIRONMENT_PROMPT,
    EXPIRY_DATE_PROMPT,
    NAME_PROMPT,
    NEED_OWNER_MESSAGE,
    NO_ASSETS_MESSAGE,
    NO_DUE_SOON_ASSETS_MESSAGE,
    NO_OVERDUE_ASSETS_MESSAGE,
    NOTES_PROMPT,
    OWNERS_HEADING,
    SAVED_ACTION,
    SERVICE_NAME_PROMPT,
    UPDATED_ACTION,
)
from certwatch.console.owner_actions import print_owners
from certwatch.console.prompts import (
    read_asset_id,
    read_owner_id,
    read_owner_id_keeping_current,
    read_text_keeping_current,
)
from certwatch.domain.asset import (
    Asset,
    AssetUpdate,
    AssetView,
    NewAsset,
)
from certwatch.service_wiring import AppServices
from certwatch.services import AssetService, OwnerService

CONSOLE_PROJECT_NAME = "General"


def add_asset(services: AppServices) -> None:
    owner_list = services.owners.list_owners()
    if not owner_list:
        print(NEED_OWNER_MESSAGE)
        return
    print(OWNERS_HEADING)
    print_owners(owner_list)
    asset = services.assets.add_asset(_read_new_asset(services))
    _print_saved_asset(asset)


def list_assets(service: AssetService) -> None:
    print_listed_assets(service.list_assets(), NO_ASSETS_MESSAGE)


def list_due_soon_assets(service: AssetService) -> None:
    print_listed_assets(
        service.list_due_soon_assets(), NO_DUE_SOON_ASSETS_MESSAGE
    )


def list_overdue_assets(service: AssetService) -> None:
    print_listed_assets(service.list_overdue_assets(), NO_OVERDUE_ASSETS_MESSAGE)


def view_asset(service: AssetService) -> None:
    assets = service.list_assets()
    if not assets:
        print(NO_ASSETS_MESSAGE)
        return
    print(ASSETS_HEADING)
    print_asset_summaries(assets)
    print_asset_detail(service.get_asset(read_asset_id()))


def update_asset(owners: OwnerService, assets: AssetService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    print(ASSETS_HEADING)
    print_asset_summaries(asset_list)
    current_asset = assets.get_asset(read_asset_id())
    print_asset_detail(current_asset)
    _print_owner_choices(owners)
    updated_asset = assets.update_asset(
        current_asset.id, _read_asset_update(current_asset)
    )
    _print_updated_asset(updated_asset)


def _print_owner_choices(owners: OwnerService) -> None:
    print(OWNERS_HEADING)
    print_owners(owners.list_owners())


def _read_new_asset(services: AppServices) -> NewAsset:
    owner_id = read_owner_id()
    return NewAsset(
        name=input(ADD_NAME_PROMPT),
        asset_type=input(f"{ASSET_TYPE_PROMPT}: "),
        environment=input(f"{ENVIRONMENT_PROMPT}: "),
        expiry_date=input(f"{EXPIRY_DATE_PROMPT}: "),
        owner_id=owner_id,
        project_id=_project_id_for_owner(services, owner_id),
        service_name=input(ADD_SERVICE_PROMPT),
        notes=input(ADD_NOTES_PROMPT),
    )


def _read_asset_update(current_asset: AssetView) -> AssetUpdate:
    return AssetUpdate(
        name=read_text_keeping_current(NAME_PROMPT, current_asset.name),
        asset_type=read_text_keeping_current(
            ASSET_TYPE_PROMPT, current_asset.asset_type
        ),
        environment=read_text_keeping_current(
            ENVIRONMENT_PROMPT, current_asset.environment
        ),
        expiry_date=read_text_keeping_current(
            EXPIRY_DATE_PROMPT, current_asset.expiry_date
        ),
        owner_id=read_owner_id_keeping_current(current_asset.owner_id),
        project_id=current_asset.project_id,
        service_name=read_text_keeping_current(
            SERVICE_NAME_PROMPT, current_asset.service_name
        ),
        notes=read_text_keeping_current(NOTES_PROMPT, current_asset.notes),
    )


def _project_id_for_owner(services: AppServices, owner_id: int) -> int:
    existing = [
        project
        for project in services.projects.list_projects_for_console()
        if project.owner_id == owner_id
    ]
    if existing:
        return existing[0].id
    return services.projects.add_project(CONSOLE_PROJECT_NAME, owner_id).id


def _print_saved_asset(asset: Asset) -> None:
    print(_written_asset_message(SAVED_ACTION, asset))


def _print_updated_asset(asset: Asset) -> None:
    print(_written_asset_message(UPDATED_ACTION, asset))


def _written_asset_message(action_label: str, asset: Asset) -> str:
    return (
        f"{action_label} asset #{asset.id}: {asset.name} "
        f"[{asset.asset_type}, {asset.environment}]"
    )
