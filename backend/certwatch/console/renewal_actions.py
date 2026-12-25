"""Console actions for renewing an asset and viewing history."""

from certwatch.console.asset_display import print_asset_detail, print_asset_summaries
from certwatch.console.asset_messages import ASSETS_HEADING, NO_ASSETS_MESSAGE
from certwatch.console.prompts import read_asset_id
from certwatch.console.renewal_messages import (
    FIRST_HISTORY_POSITION,
    NEW_EXPIRY_PROMPT,
    NO_RENEWAL_HISTORY_MESSAGE,
    RENEWAL_HISTORY_HEADING,
    RENEWAL_HISTORY_ROW,
    RENEWAL_NOTE_PROMPT,
    RENEWED_ACTION,
)
from certwatch.domain.asset import AssetView
from certwatch.domain.renewal import Renewal, RenewalRequest
from certwatch.services.asset_service import AssetService
from certwatch.services.renewal_service import RenewalService


def renew_asset(assets: AssetService, renewals: RenewalService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    current_asset = _choose_asset(assets, asset_list)
    print_asset_detail(current_asset)
    renewed_asset = renewals.renew_asset(_read_renewal_request(current_asset.id))
    _print_renewed_asset(assets.get_asset(renewed_asset.id))


def view_renewal_history(assets: AssetService, renewals: RenewalService) -> None:
    asset_list = assets.list_assets()
    if not asset_list:
        print(NO_ASSETS_MESSAGE)
        return
    current_asset = _choose_asset(assets, asset_list)
    _print_renewal_history(
        current_asset, renewals.list_renewal_history(current_asset.id)
    )


def _choose_asset(assets: AssetService, asset_list: list[AssetView]) -> AssetView:
    print(ASSETS_HEADING)
    print_asset_summaries(asset_list)
    return assets.get_asset(read_asset_id())


def _read_renewal_request(asset_id: int) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset_id,
        new_expiry_date=input(NEW_EXPIRY_PROMPT),
        note=input(RENEWAL_NOTE_PROMPT),
    )


def _print_renewed_asset(asset: AssetView) -> None:
    print(f"{RENEWED_ACTION} asset #{asset.id}: {asset.name}")
    print_asset_detail(asset)


def _print_renewal_history(asset: AssetView, history: list[Renewal]) -> None:
    if not history:
        print(NO_RENEWAL_HISTORY_MESSAGE)
        return
    print(
        RENEWAL_HISTORY_HEADING.format(asset_name=asset.name, asset_id=asset.id)
    )
    for position, renewal in enumerate(history, start=FIRST_HISTORY_POSITION):
        print(_history_row(position, renewal))


def _history_row(position: int, renewal: Renewal) -> str:
    return RENEWAL_HISTORY_ROW.format(
        position=position,
        old_expiry_date=renewal.old_expiry_date,
        new_expiry_date=renewal.new_expiry_date,
        renewed_on=renewal.renewed_on,
        note=renewal.note,
    )
