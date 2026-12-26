"""Map domain records to JSON objects."""

from certwatch.domain.asset import AssetView
from certwatch.domain.demo_seed import DemoSeedResult
from certwatch.domain.owner import Owner
from certwatch.domain.renewal import Renewal
from certwatch.domain.report import AssetSummary, GroupCount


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


def renewal_json(renewal: Renewal) -> dict[str, object]:
    return {
        "id": renewal.id,
        "asset_id": renewal.asset_id,
        "old_expiry_date": renewal.old_expiry_date,
        "new_expiry_date": renewal.new_expiry_date,
        "renewed_on": renewal.renewed_on,
        "note": renewal.note,
    }


def group_count_json(group_count: GroupCount) -> dict[str, object]:
    return {
        "label": group_count.label,
        "count": group_count.count,
    }


def summary_json(summary: AssetSummary) -> dict[str, object]:
    return {
        "total_assets": summary.total_assets,
        "overdue_count": summary.overdue_count,
        "due_soon_count": summary.due_soon_count,
        "ok_count": summary.ok_count,
        "counts_by_environment": [
            group_count_json(group_count)
            for group_count in summary.counts_by_environment
        ],
        "counts_by_owner": [
            group_count_json(group_count)
            for group_count in summary.counts_by_owner
        ],
    }


def demo_seed_json(result: DemoSeedResult) -> dict[str, object]:
    return {
        "owner_count": result.owner_count,
        "asset_count": result.asset_count,
        "renewal_count": result.renewal_count,
    }
