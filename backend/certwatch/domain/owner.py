"""Owner domain model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Owner:
    id: int
    name: str
    email: str
