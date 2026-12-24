"""Console actions for asset registration, listing, detail, and update."""

from certwatch.console.owner_actions import print_owners
from certwatch.console.prompts import (
    read_asset_id,
    read_owner_id,
    read_owner_id_keeping_current,
    read_text_keeping_current,
)
from certwatch.domain.asset import (
    ALLOWED_ASSET_TYPES,
    ALLOWED_ENVIRONMENTS,
    Asset,
    AssetUpdate,
    AssetView,
    NewAsset,
)
from certwatch.services import AssetService, OwnerService

ASSET_TYPE_PROMPT = f"Type ({' / '.join(ALLOWED_ASSET_TYPES)})"
ENVIRONMENT_PROMPT = f"Environment ({' / '.join(ALLOWED_ENVIRONMENTS)})"
EXPIRY_DATE_PROMPT = "Expiry date (YYYY-MM-DD)"


def add_asset(owners: OwnerService, assets: AssetService) -> None:
    owner_list = owners.list_owners()
    if not owner_list:
        print("Add an owner before adding an asset.")
        return
    print("Owners:")
    print_owners(owner_list)
    asset = assets.add_asset(_read_new_asset())
    _print_written_asset("Saved", asset)


def list_assets(service: AssetService) -> None:
    assets = service.list_assets()
    if not assets:
        print("No assets yet.")
        return
    _print_asset_summaries(assets)


def view_asset(service: AssetService) -> None:
    assets = service.list_assets()
    if not assets:
        print("No assets yet.")
        return
    print("Assets:")
    _print_asset_summaries(assets)
    _print_asset_detail(service.get_asset(read_asset_id()))


def update_asset(owners: OwnerService, assets: AssetService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print("No assets yet.")
        return
    print("Assets:")
    _print_asset_summaries(asset_list)
    current_asset = assets.get_asset(read_asset_id())
    _print_asset_detail(current_asset)
    _print_owner_choices(owners)
    updated_asset = assets.update_asset(
        current_asset.id, _read_asset_update(current_asset)
    )
    _print_written_asset("Updated", updated_asset)


def _print_owner_choices(owners: OwnerService) -> None:
    print("Owners:")
    print_owners(owners.list_owners())


def _read_new_asset() -> NewAsset:
    return NewAsset(
        name=input("Name: "),
        asset_type=input(f"{ASSET_TYPE_PROMPT}: "),
        environment=input(f"{ENVIRONMENT_PROMPT}: "),
        expiry_date=input(f"{EXPIRY_DATE_PROMPT}: "),
        owner_id=read_owner_id(),
        service_name=input("Service name: "),
        notes=input("Notes (optional): "),
    )


def _read_asset_update(current_asset: AssetView) -> AssetUpdate:
    return AssetUpdate(
        name=read_text_keeping_current("Name", current_asset.name),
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
            "Service name", current_asset.service_name
        ),
        notes=read_text_keeping_current("Notes (optional)", current_asset.notes),
    )


def _print_written_asset(action_label: str, asset: Asset) -> None:
    print(
        f"{action_label} asset #{asset.id}: {asset.name} "
        f"[{asset.asset_type}, {asset.environment}]"
    )


def _print_asset_summaries(assets: list[AssetView]) -> None:
    for asset in assets:
        _print_asset_summary(asset)


def _print_asset_summary(asset: AssetView) -> None:
    print(
        f"{asset.id}. {asset.name} | {asset.asset_type} | "
        f"{asset.environment} | {asset.owner_name} | {asset.expiry_date}"
    )


def _print_asset_detail(asset: AssetView) -> None:
    print(f"Id: {asset.id}")
    print(f"Name: {asset.name}")
    print(f"Type: {asset.asset_type}")
    print(f"Environment: {asset.environment}")
    print(f"Expiry date: {asset.expiry_date}")
    print(f"Owner: {asset.owner_name} (#{asset.owner_id})")
    print(f"Service: {asset.service_name}")
    print(f"Notes: {asset.notes}")
    print(f"Status: {asset.status}")
