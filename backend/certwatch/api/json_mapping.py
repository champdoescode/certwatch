"""Map domain records to JSON objects."""

from certwatch.api.api_messages import TOKEN_TYPE_BEARER
from certwatch.domain.account import Account, IssuedToken
from certwatch.domain.asset import AssetView
from certwatch.domain.demo_seed import DemoSeedResult
from certwatch.domain.owner import Owner
from certwatch.domain.project import Project, ProjectSummary, ProjectView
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
        "project_id": asset.project_id,
        "project_name": asset.project_name,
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


def account_json(account: Account) -> dict[str, object]:
    return {
        "id": account.id,
        "email": account.email,
        "role": account.role,
        "owner_id": account.owner_id,
        "display_name": account.display_name,
    }


def login_json(issued: IssuedToken) -> dict[str, object]:
    return {
        "token": issued.token,
        "token_type": TOKEN_TYPE_BEARER,
        "expires_at": issued.expires_at.isoformat(),
        "account": account_json(issued.account),
    }


def project_json(project: Project) -> dict[str, object]:
    return {
        "id": project.id,
        "name": project.name,
        "owner_id": project.owner_id,
    }


def project_view_json(project: ProjectView) -> dict[str, object]:
    return {
        "id": project.id,
        "name": project.name,
        "owner_id": project.owner_id,
        "owner_name": project.owner_name,
        "asset_count": project.asset_count,
        "overdue_count": project.overdue_count,
        "due_soon_count": project.due_soon_count,
        "ok_count": project.ok_count,
        "action_status": project.action_status,
    }


def project_summary_json(summary: ProjectSummary) -> dict[str, object]:
    return {
        "total_projects": summary.total_projects,
        "projects_needing_action": summary.projects_needing_action,
        "overdue_project_count": summary.overdue_project_count,
        "due_soon_project_count": summary.due_soon_project_count,
        "ok_project_count": summary.ok_project_count,
        "projects": [project_view_json(project) for project in summary.projects],
    }
