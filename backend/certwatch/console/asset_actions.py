"""Console actions for asset registration, listing, detail, and update."""

from certwatch.console.asset_messages import (
    ADD_NAME_PROMPT,
    ADD_NOTES_PROMPT,
    ADD_SERVICE_PROMPT,
    ASSET_TYPE_PROMPT,
    ASSETS_HEADING,
    DAYS_OVERDUE_SUFFIX,
    DAYS_REMAINING_SUFFIX,
    DUE_TODAY_MESSAGE,
    ENVIRONMENT_PROMPT,
    EXPIRY_DATE_PROMPT,
    EXPIRY_STATUS_LABEL,
    LIFECYCLE_LABEL,
    NAME_PROMPT,
    NEED_OWNER_MESSAGE,
    NO_ASSETS_MESSAGE,
    NOTES_PROMPT,
    ONE_DAY_OVERDUE,
    ONE_DAY_REMAINING,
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
from certwatch.services import AssetService, OwnerService


def add_asset(owners: OwnerService, assets: AssetService) -> None:
    owner_list = owners.list_owners()
    if not owner_list:
        print(NEED_OWNER_MESSAGE)
        return
    print(OWNERS_HEADING)
    print_owners(owner_list)
    asset = assets.add_asset(_read_new_asset())
    _print_saved_asset(asset)


def list_assets(service: AssetService) -> None:
    assets = service.list_assets()
    if not assets:
        print(NO_ASSETS_MESSAGE)
        return
    _print_asset_summaries(assets)


def view_asset(service: AssetService) -> None:
    assets = service.list_assets()
    if not assets:
        print(NO_ASSETS_MESSAGE)
        return
    print(ASSETS_HEADING)
    _print_asset_summaries(assets)
    _print_asset_detail(service.get_asset(read_asset_id()))


def update_asset(owners: OwnerService, assets: AssetService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    print(ASSETS_HEADING)
    _print_asset_summaries(asset_list)
    current_asset = assets.get_asset(read_asset_id())
    _print_asset_detail(current_asset)
    _print_owner_choices(owners)
    updated_asset = assets.update_asset(
        current_asset.id, _read_asset_update(current_asset)
    )
    _print_updated_asset(updated_asset)


def _print_owner_choices(owners: OwnerService) -> None:
    print(OWNERS_HEADING)
    print_owners(owners.list_owners())


def _read_new_asset() -> NewAsset:
    return NewAsset(
        name=input(ADD_NAME_PROMPT),
        asset_type=input(f"{ASSET_TYPE_PROMPT}: "),
        environment=input(f"{ENVIRONMENT_PROMPT}: "),
        expiry_date=input(f"{EXPIRY_DATE_PROMPT}: "),
        owner_id=read_owner_id(),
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
        service_name=read_text_keeping_current(
            SERVICE_NAME_PROMPT, current_asset.service_name
        ),
        notes=read_text_keeping_current(NOTES_PROMPT, current_asset.notes),
    )


def _print_saved_asset(asset: Asset) -> None:
    print(_written_asset_message(SAVED_ACTION, asset))


def _print_updated_asset(asset: Asset) -> None:
    print(_written_asset_message(UPDATED_ACTION, asset))


def _written_asset_message(action_label: str, asset: Asset) -> str:
    return (
        f"{action_label} asset #{asset.id}: {asset.name} "
        f"[{asset.asset_type}, {asset.environment}]"
    )


def _print_asset_summaries(assets: list[AssetView]) -> None:
    for asset in assets:
        _print_asset_summary(asset)


def _print_asset_summary(asset: AssetView) -> None:
    print(
        f"{asset.id}. {asset.name} | {asset.asset_type} | "
        f"{asset.environment} | {asset.owner_name} | {asset.expiry_date} | "
        f"{asset.expiry_status} | {_expiry_timing_text(asset.days_until_expiry)}"
    )


def _print_asset_detail(asset: AssetView) -> None:
    print(f"Id: {asset.id}")
    print(f"Name: {asset.name}")
    print(f"Type: {asset.asset_type}")
    print(f"Environment: {asset.environment}")
    print(f"Expiry date: {asset.expiry_date}")
    print(f"{EXPIRY_STATUS_LABEL}: {asset.expiry_status}")
    print(_expiry_timing_text(asset.days_until_expiry))
    print(f"Owner: {asset.owner_name} (#{asset.owner_id})")
    print(f"Service: {asset.service_name}")
    print(f"Notes: {asset.notes}")
    print(f"{LIFECYCLE_LABEL}: {asset.status}")


def _expiry_timing_text(days_until_expiry: int) -> str:
    if days_until_expiry < 0:
        return _overdue_text(-days_until_expiry)
    if days_until_expiry == 0:
        return DUE_TODAY_MESSAGE
    return _remaining_text(days_until_expiry)


def _overdue_text(days_overdue: int) -> str:
    if days_overdue == 1:
        return ONE_DAY_OVERDUE
    return f"{days_overdue} {DAYS_OVERDUE_SUFFIX}"


def _remaining_text(days_remaining: int) -> str:
    if days_remaining == 1:
        return ONE_DAY_REMAINING
    return f"{days_remaining} {DAYS_REMAINING_SUFFIX}"

