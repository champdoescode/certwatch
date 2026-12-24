"""Asset domain models and allowed metadata values."""

from dataclasses import dataclass

ASSET_TYPE_CERTIFICATE = "certificate"
ASSET_TYPE_API_TOKEN = "api_token"
ASSET_TYPE_CLIENT_SECRET = "client_secret"
ALLOWED_ASSET_TYPES = (
    ASSET_TYPE_CERTIFICATE,
    ASSET_TYPE_API_TOKEN,
    ASSET_TYPE_CLIENT_SECRET,
)

ENVIRONMENT_DEV = "dev"
ENVIRONMENT_QA = "qa"
ENVIRONMENT_PROD = "prod"
ALLOWED_ENVIRONMENTS = (
    ENVIRONMENT_DEV,
    ENVIRONMENT_QA,
    ENVIRONMENT_PROD,
)

LIFECYCLE_STATUS_ACTIVE = "active"


@dataclass(frozen=True)
class NewAsset:
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    service_name: str
    notes: str = ""


@dataclass(frozen=True)
class AssetUpdate:
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    service_name: str
    notes: str = ""


@dataclass(frozen=True)
class Asset:
    id: int
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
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
    service_name: str
    notes: str
    status: str
