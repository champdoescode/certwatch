"""Summary report totals and grouped counts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GroupCount:
    label: str
    count: int


@dataclass(frozen=True)
class ClassifiedAsset:
    environment: str
    owner_id: int
    owner_name: str
    expiry_status: str


@dataclass(frozen=True)
class AssetSummary:
    total_assets: int
    overdue_count: int
    due_soon_count: int
    ok_count: int
    counts_by_environment: tuple[GroupCount, ...]
    counts_by_owner: tuple[GroupCount, ...]
