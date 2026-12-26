"""Build a classified asset view for listing and reports."""

from certwatch.domain.asset import Asset, AssetView
from certwatch.domain.expiry import ExpiryClassification


def classified_asset_view(
    asset: Asset,
    owner_name: str,
    project_name: str,
    classification: ExpiryClassification,
) -> AssetView:
    return AssetView(
        id=asset.id,
        name=asset.name,
        asset_type=asset.asset_type,
        environment=asset.environment,
        expiry_date=asset.expiry_date,
        owner_id=asset.owner_id,
        owner_name=owner_name,
        project_id=asset.project_id,
        project_name=project_name,
        service_name=asset.service_name,
        notes=asset.notes,
        status=asset.status,
        expiry_status=classification.expiry_status,
        days_until_expiry=classification.days_until_expiry,
    )
