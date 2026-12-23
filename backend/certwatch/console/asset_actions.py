"""Console actions for asset registration, listing, and detail."""

from certwatch.console.owner_actions import print_owners
from certwatch.console.prompts import read_asset_id, read_owner_id
from certwatch.domain.asset import Asset, AssetView, NewAsset
from certwatch.services import AssetService, OwnerService


def add_asset(owners: OwnerService, assets: AssetService) -> None:
    owner_list = owners.list_owners()
    if not owner_list:
        print("Add an owner before adding an asset.")
        return
    print("Owners:")
    print_owners(owner_list)
    asset = assets.add_asset(_read_new_asset())
    _print_saved_asset(asset)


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


def _read_new_asset() -> NewAsset:
    return NewAsset(
        name=input("Name: "),
        asset_type=input("Type (certificate / api_token / client_secret): "),
        environment=input("Environment (dev / qa / prod): "),
        expiry_date=input("Expiry date (YYYY-MM-DD): "),
        owner_id=read_owner_id(),
        service_name=input("Service name: "),
        notes=input("Notes (optional): "),
    )


def _print_saved_asset(asset: Asset) -> None:
    print(
        f"Saved asset #{asset.id}: {asset.name} "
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
