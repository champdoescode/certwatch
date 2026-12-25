"""Console action for reassigning an asset owner."""

from certwatch.console.asset_display import print_asset_detail, print_asset_summaries
from certwatch.console.asset_messages import (
    ASSETS_HEADING,
    NO_ASSETS_MESSAGE,
    OWNERS_HEADING,
)
from certwatch.console.owner_actions import print_owners
from certwatch.console.prompts import read_asset_id, read_owner_id
from certwatch.console.reassignment_messages import (
    NO_OWNERS_FOR_REASSIGNMENT,
    REASSIGNED_ACTION,
)
from certwatch.domain.asset import AssetView
from certwatch.services.asset_service import AssetService
from certwatch.services.owner_service import OwnerService


def reassign_owner(owners: OwnerService, assets: AssetService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    current_asset = _choose_asset(assets, asset_list)
    print_asset_detail(current_asset)
    owner_list = owners.list_owners()
    if not owner_list:
        print(NO_OWNERS_FOR_REASSIGNMENT)
        return
    print(OWNERS_HEADING)
    print_owners(owner_list)
    updated_asset = assets.reassign_owner(current_asset.id, read_owner_id())
    _print_reassigned_asset(assets.get_asset(updated_asset.id))


def _choose_asset(assets: AssetService, asset_list: list[AssetView]) -> AssetView:
    print(ASSETS_HEADING)
    print_asset_summaries(asset_list)
    return assets.get_asset(read_asset_id())


def _print_reassigned_asset(asset: AssetView) -> None:
    print(f"{REASSIGNED_ACTION} asset #{asset.id}: {asset.name}")
    print_asset_detail(asset)
