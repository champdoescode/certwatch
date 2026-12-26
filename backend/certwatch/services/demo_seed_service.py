"""Load fake owners, projects, assets, and one renewal for local demos."""

from dataclasses import dataclass
from datetime import date, timedelta

from certwatch.clock import Clock
from certwatch.domain.asset import Asset, NewAsset
from certwatch.domain.demo_seed import DemoSeedResult
from certwatch.domain.demo_seed_errors import DemoSeedError
from certwatch.domain.renewal import RenewalRequest
from certwatch.services.asset_service import AssetService
from certwatch.services.auth_service import AuthService
from certwatch.services.demo_seed_data import (
    DEMO_ASSETS,
    DEMO_OWNER_PASSWORD,
    DEMO_OWNERS,
    DEMO_RENEWALS,
    DemoAsset,
    DemoRenewal,
)
from certwatch.services.owner_service import OwnerService
from certwatch.services.project_service import ProjectService
from certwatch.services.renewal_service import RenewalService

MISSING_DEMO_OWNER = "Demo owner email is missing: {email}"
MISSING_DEMO_ASSET = "Demo asset is missing: {name}"
MISSING_DEMO_PROJECT = "Demo project is missing: {name}"


@dataclass(frozen=True)
class DemoSeedDependencies:
    owners: OwnerService
    assets: AssetService
    projects: ProjectService
    auth: AuthService
    renewals: RenewalService
    clock: Clock


class DemoSeedService:
    def __init__(self, dependencies: DemoSeedDependencies) -> None:
        self._owners = dependencies.owners
        self._assets = dependencies.assets
        self._projects = dependencies.projects
        self._auth = dependencies.auth
        self._renewals = dependencies.renewals
        self._clock = dependencies.clock

    def load_demo_data(self) -> DemoSeedResult:
        today = self._clock.today()
        owner_ids_by_email = self._add_owners()
        project_ids = self._add_projects(owner_ids_by_email)
        assets_by_name = self._add_assets(today, owner_ids_by_email, project_ids)
        self._record_renewals(today, assets_by_name)
        return DemoSeedResult(
            owner_count=len(DEMO_OWNERS),
            asset_count=len(DEMO_ASSETS),
            renewal_count=len(DEMO_RENEWALS),
        )

    def _add_owners(self) -> dict[str, int]:
        owner_ids_by_email: dict[str, int] = {}
        for demo_owner in DEMO_OWNERS:
            owner = self._owners.add_owner(demo_owner.name, demo_owner.email)
            self._auth.add_owner_account(owner, DEMO_OWNER_PASSWORD)
            owner_ids_by_email[owner.email] = owner.id
        return owner_ids_by_email

    def _add_projects(
        self, owner_ids_by_email: dict[str, int]
    ) -> dict[tuple[int, str], int]:
        project_ids: dict[tuple[int, str], int] = {}
        for demo_asset in DEMO_ASSETS:
            owner_id = _owner_id(owner_ids_by_email, demo_asset.owner_email)
            key = (owner_id, demo_asset.project_name)
            if key in project_ids:
                continue
            project = self._projects.add_project(demo_asset.project_name, owner_id)
            project_ids[key] = project.id
        return project_ids

    def _add_assets(
        self,
        today: date,
        owner_ids_by_email: dict[str, int],
        project_ids: dict[tuple[int, str], int],
    ) -> dict[str, Asset]:
        assets_by_name: dict[str, Asset] = {}
        for demo_asset in DEMO_ASSETS:
            saved_asset = self._assets.add_asset(
                _new_asset(demo_asset, today, owner_ids_by_email, project_ids)
            )
            assets_by_name[saved_asset.name] = saved_asset
        return assets_by_name

    def _record_renewals(
        self, today: date, assets_by_name: dict[str, Asset]
    ) -> None:
        for demo_renewal in DEMO_RENEWALS:
            asset = _asset_named(assets_by_name, demo_renewal.asset_name)
            self._renewals.renew_asset(_renewal_request(asset, demo_renewal, today))


def _new_asset(
    demo_asset: DemoAsset,
    today: date,
    owner_ids_by_email: dict[str, int],
    project_ids: dict[tuple[int, str], int],
) -> NewAsset:
    owner_id = _owner_id(owner_ids_by_email, demo_asset.owner_email)
    return NewAsset(
        name=demo_asset.name,
        asset_type=demo_asset.asset_type,
        environment=demo_asset.environment,
        expiry_date=_expiry_date(today, _initial_expiry_offset(demo_asset)),
        owner_id=owner_id,
        project_id=_project_id(project_ids, owner_id, demo_asset.project_name),
        service_name=demo_asset.service_name,
        notes=demo_asset.notes,
    )


def _renewal_request(
    asset: Asset, demo_renewal: DemoRenewal, today: date
) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset.id,
        new_expiry_date=_expiry_date(today, demo_renewal.new_expiry_offset_days),
        note=demo_renewal.note,
    )


def _initial_expiry_offset(demo_asset: DemoAsset) -> int:
    for demo_renewal in DEMO_RENEWALS:
        if demo_renewal.asset_name == demo_asset.name:
            return demo_renewal.old_expiry_offset_days
    return demo_asset.expiry_offset_days


def _owner_id(owner_ids_by_email: dict[str, int], email: str) -> int:
    if email not in owner_ids_by_email:
        raise DemoSeedError(MISSING_DEMO_OWNER.format(email=email))
    return owner_ids_by_email[email]


def _project_id(
    project_ids: dict[tuple[int, str], int], owner_id: int, name: str
) -> int:
    key = (owner_id, name)
    if key not in project_ids:
        raise DemoSeedError(MISSING_DEMO_PROJECT.format(name=name))
    return project_ids[key]


def _asset_named(assets_by_name: dict[str, Asset], name: str) -> Asset:
    if name not in assets_by_name:
        raise DemoSeedError(MISSING_DEMO_ASSET.format(name=name))
    return assets_by_name[name]


def _expiry_date(today: date, offset_days: int) -> str:
    return (today + timedelta(days=offset_days)).isoformat()
