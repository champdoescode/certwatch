"""Asset domain models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AssetFields:
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    project_id: int
    service_name: str
    notes: str = ""


@dataclass(frozen=True)
class NewAsset(AssetFields):
    """Writable fields used when registering an asset."""


@dataclass(frozen=True)
class AssetUpdate(AssetFields):
    """Writable fields used when updating an asset."""


@dataclass(frozen=True)
class Asset:
    id: int
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    project_id: int
    service_name: str
    notes: str
    status: str


@dataclass(frozen=True)
class AssetView:
    id: int
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    owner_name: str
    project_id: int
    project_name: str
    service_name: str
    notes: str
    status: str
    expiry_status: str
    days_until_expiry: int
