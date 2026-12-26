"""Map domain records to JSON objects."""

from certwatch.domain.asset import AssetView
from certwatch.domain.owner import Owner


def owner_json(owner: Owner) -> dict[str, object]:
    return {
        "id": owner.id,
        "name": owner.name,
        "email": owner.email,
    }


def asset_view_json(asset: AssetView) -> dict[str, object]:
    return {
        "id": asset.id,
        "name": asset.name,
        "asset_type": asset.asset_type,
        "environment": asset.environment,
        "expiry_date": asset.expiry_date,
        "owner_id": asset.owner_id,
        "owner_name": asset.owner_name,
        "service_name": asset.service_name,
        "notes": asset.notes,
        "status": asset.status,
        "expiry_status": asset.expiry_status,
        "days_until_expiry": asset.days_until_expiry,
    }
