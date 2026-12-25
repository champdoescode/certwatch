"""Demo seed result."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DemoSeedResult:
    owner_count: int
    asset_count: int
    renewal_count: int
