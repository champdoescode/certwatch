"""Count classified assets by expiry status, environment, and owner."""

from dataclasses import dataclass

from certwatch.domain.asset_values import ALLOWED_ENVIRONMENTS
from certwatch.domain.report import ClassifiedAsset, GroupCount

EMPTY_COUNT = 0
COUNT_STEP = 1


@dataclass(frozen=True)
class _OwnerCount:
    owner_name: str
    owner_id: int
    count: int


def status_count(
    classified_assets: list[ClassifiedAsset], expiry_status: str
) -> int:
    return len(
        [
            asset
            for asset in classified_assets
            if asset.expiry_status == expiry_status
        ]
    )


def environment_counts(
    classified_assets: list[ClassifiedAsset],
) -> tuple[GroupCount, ...]:
    counts = _counts_by_environment(classified_assets)
    ordered_labels = _environment_labels(counts)
    return _group_counts(ordered_labels, counts)


def owner_counts(
    classified_assets: list[ClassifiedAsset],
) -> tuple[GroupCount, ...]:
    ordered_owner_counts = sorted(
        _owner_count_rows(classified_assets), key=_owner_sort_order
    )
    return tuple(
        GroupCount(label=owner_count.owner_name, count=owner_count.count)
        for owner_count in ordered_owner_counts
    )


def _counts_by_environment(
    classified_assets: list[ClassifiedAsset],
) -> dict[str, int]:
    counts: dict[str, int] = {}
    for asset in classified_assets:
        environment = asset.environment
        counts[environment] = counts.get(environment, EMPTY_COUNT) + COUNT_STEP
    return counts


def _environment_labels(counts: dict[str, int]) -> list[str]:
    known_labels = [
        environment
        for environment in ALLOWED_ENVIRONMENTS
        if environment in counts
    ]
    extra_labels = sorted(
        environment
        for environment in counts
        if environment not in ALLOWED_ENVIRONMENTS
    )
    return [*known_labels, *extra_labels]


def _owner_sort_order(owner_count: _OwnerCount) -> tuple[str, int]:
    return (owner_count.owner_name, owner_count.owner_id)


def _owner_count_rows(
    classified_assets: list[ClassifiedAsset],
) -> list[_OwnerCount]:
    counts_by_owner_id = _counts_by_owner_id(classified_assets)
    owner_names = _owner_names_by_id(classified_assets)
    return [
        _OwnerCount(
            owner_name=owner_names[owner_id],
            owner_id=owner_id,
            count=counts_by_owner_id[owner_id],
        )
        for owner_id in counts_by_owner_id
    ]


def _counts_by_owner_id(
    classified_assets: list[ClassifiedAsset],
) -> dict[int, int]:
    counts: dict[int, int] = {}
    for asset in classified_assets:
        counts[asset.owner_id] = (
            counts.get(asset.owner_id, EMPTY_COUNT) + COUNT_STEP
        )
    return counts


def _owner_names_by_id(
    classified_assets: list[ClassifiedAsset],
) -> dict[int, str]:
    return {asset.owner_id: asset.owner_name for asset in classified_assets}


def _group_counts(
    labels: list[str], counts: dict[str, int]
) -> tuple[GroupCount, ...]:
    return tuple(
        GroupCount(label=label, count=counts[label]) for label in labels
    )
