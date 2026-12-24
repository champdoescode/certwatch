"""Checks for due-soon and overdue asset lists."""

from certwatch.services.asset_service import AssetService
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import service_with_owner

OVERDUE_ASSET_NAME = "GitHub Actions deploy token"
DUE_SOON_ASSET_NAME = "staging.internal TLS"
OK_ASSET_NAME = "Payment gateway client secret"
OVERDUE_EXPIRY_DATE = "2026-12-21"
DUE_SOON_EXPIRY_DATE = "2027-01-07"
OK_EXPIRY_DATE = "2027-01-15"


def test_list_due_soon_assets_returns_only_due_soon_assets() -> None:
    service = _service_with_mixed_expiry_assets()

    assets = service.list_due_soon_assets()

    assert [asset.name for asset in assets] == [DUE_SOON_ASSET_NAME]


def test_list_overdue_assets_returns_only_overdue_assets() -> None:
    service = _service_with_mixed_expiry_assets()

    assets = service.list_overdue_assets()

    assert [asset.name for asset in assets] == [OVERDUE_ASSET_NAME]


def test_list_due_soon_assets_returns_empty_when_none_match() -> None:
    service = service_with_owner()
    service.add_asset(valid_new_asset(expiry_date=OK_EXPIRY_DATE))

    assets = service.list_due_soon_assets()

    assert assets == []


def test_list_overdue_assets_returns_empty_when_none_match() -> None:
    service = service_with_owner()
    service.add_asset(valid_new_asset(expiry_date=OK_EXPIRY_DATE))

    assets = service.list_overdue_assets()

    assert assets == []


def test_list_due_soon_assets_includes_owner_name() -> None:
    service = service_with_owner()
    service.add_asset(
        valid_new_asset(
            name=DUE_SOON_ASSET_NAME,
            expiry_date=DUE_SOON_EXPIRY_DATE,
        )
    )

    assets = service.list_due_soon_assets()

    assert assets[0].owner_name == "Alice Platform"


def _service_with_mixed_expiry_assets() -> AssetService:
    service = service_with_owner()
    service.add_asset(
        valid_new_asset(name=OK_ASSET_NAME, expiry_date=OK_EXPIRY_DATE)
    )
    service.add_asset(
        valid_new_asset(
            name=DUE_SOON_ASSET_NAME,
            expiry_date=DUE_SOON_EXPIRY_DATE,
        )
    )
    service.add_asset(
        valid_new_asset(
            name=OVERDUE_ASSET_NAME,
            expiry_date=OVERDUE_EXPIRY_DATE,
        )
    )
    return service
