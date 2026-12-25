"""Console display for asset lists and detail."""

from certwatch.console.asset_messages import (
    EXPIRY_STATUS_LABEL,
    LIFECYCLE_LABEL,
)
from certwatch.console.asset_timing import expiry_timing_text
from certwatch.domain.asset import AssetView


def print_listed_assets(assets: list[AssetView], empty_message: str) -> None:
    if not assets:
        print(empty_message)
        return
    print_asset_summaries(assets)


def print_asset_summaries(assets: list[AssetView]) -> None:
    for asset in assets:
        _print_asset_summary(asset)


def print_asset_detail(asset: AssetView) -> None:
    print(f"Id: {asset.id}")
    print(f"Name: {asset.name}")
    print(f"Type: {asset.asset_type}")
    print(f"Environment: {asset.environment}")
    print(f"Expiry date: {asset.expiry_date}")
    print(f"{EXPIRY_STATUS_LABEL}: {asset.expiry_status}")
    print(expiry_timing_text(asset.days_until_expiry))
    print(f"Owner: {asset.owner_name} (#{asset.owner_id})")
    print(f"Service: {asset.service_name}")
    print(f"Notes: {asset.notes}")
    print(f"{LIFECYCLE_LABEL}: {asset.status}")


def _print_asset_summary(asset: AssetView) -> None:
    print(
        f"{asset.id}. {asset.name} | {asset.asset_type} | "
        f"{asset.environment} | {asset.owner_name} | {asset.expiry_date} | "
        f"{asset.expiry_status} | {expiry_timing_text(asset.days_until_expiry)}"
    )
