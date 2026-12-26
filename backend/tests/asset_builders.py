"""Shared builders for asset service tests."""

from certwatch.domain.asset import AssetUpdate, NewAsset
from certwatch.domain.asset_values import ASSET_TYPE_CERTIFICATE, ENVIRONMENT_PROD

DEFAULT_OWNER_ID = 1
DEFAULT_PROJECT_ID = 1
DEFAULT_ASSET_NAME = "api.company.com TLS"
DEFAULT_SERVICE_NAME = "edge-gateway"
DEFAULT_EXPIRY_DATE = "2027-01-15"


def valid_new_asset(**overrides: object) -> NewAsset:
    values: dict[str, object] = {
        "name": DEFAULT_ASSET_NAME,
        "asset_type": ASSET_TYPE_CERTIFICATE,
        "environment": ENVIRONMENT_PROD,
        "expiry_date": DEFAULT_EXPIRY_DATE,
        "owner_id": DEFAULT_OWNER_ID,
        "project_id": DEFAULT_PROJECT_ID,
        "service_name": DEFAULT_SERVICE_NAME,
        "notes": "",
    }
    values.update(overrides)
    return NewAsset(**values)


def valid_asset_update(**overrides: object) -> AssetUpdate:
    values: dict[str, object] = {
        "name": DEFAULT_ASSET_NAME,
        "asset_type": ASSET_TYPE_CERTIFICATE,
        "environment": ENVIRONMENT_PROD,
        "expiry_date": DEFAULT_EXPIRY_DATE,
        "owner_id": DEFAULT_OWNER_ID,
        "project_id": DEFAULT_PROJECT_ID,
        "service_name": DEFAULT_SERVICE_NAME,
        "notes": "",
    }
    values.update(overrides)
    return AssetUpdate(**values)
