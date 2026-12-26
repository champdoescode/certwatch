"""JSON request bodies for owner, asset, renewal, and reassignment writes."""

from pydantic import BaseModel

from certwatch.domain.asset import AssetUpdate, NewAsset
from certwatch.domain.renewal import RenewalRequest


class OwnerCreateRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class ProjectCreateRequest(BaseModel):
    name: str
    owner_id: int | None = None


class AssetWriteRequest(BaseModel):
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    project_id: int
    service_name: str
    notes: str = ""


class RenewalCreateRequest(BaseModel):
    new_expiry_date: str
    note: str = ""


class OwnerReassignRequest(BaseModel):
    owner_id: int


def new_asset_from_request(payload: AssetWriteRequest) -> NewAsset:
    return NewAsset(**payload.model_dump())


def asset_update_from_request(payload: AssetWriteRequest) -> AssetUpdate:
    return AssetUpdate(**payload.model_dump())


def renewal_request_from(
    asset_id: int, payload: RenewalCreateRequest
) -> RenewalRequest:
    return RenewalRequest(
        asset_id=asset_id,
        new_expiry_date=payload.new_expiry_date,
        note=payload.note,
    )
