"""Console actions for renewing an asset."""

from certwatch.console.asset_display import print_asset_detail, print_asset_summaries
from certwatch.console.asset_messages import ASSETS_HEADING, NO_ASSETS_MESSAGE
from certwatch.console.prompts import read_asset_id
from certwatch.console.renewal_messages import (
    NEW_EXPIRY_PROMPT,
    RENEWAL_NOTE_PROMPT,
    RENEWED_ACTION,
)
from certwatch.domain.asset import AssetView
from certwatch.domain.renewal import RenewalRequest
from certwatch.services.asset_service import AssetService
from certwatch.services.renewal_service import RenewalService


def renew_asset(assets: AssetService, renewals: RenewalService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    print(ASSETS_HEADING)
    print_asset_summaries(asset_list)
    current_asset = assets.get_asset(read_asset_id())
    print_asset_detail(current_asset)
    renewed_asset = renewals.renew_asset(_read_renewal_request(current_asset.id))
    _print_renewed_asset(assets.get_asset(renewed_asset.id))


def _read_renewal_request(asset_id: int) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset_id,
        new_expiry_date=input(NEW_EXPIRY_PROMPT),
        note=input(RENEWAL_NOTE_PROMPT),
    )


def _print_renewed_asset(asset: AssetView) -> None:
    print(f"{RENEWED_ACTION} asset #{asset.id}: {asset.name}")
    print_asset_detail(asset)
