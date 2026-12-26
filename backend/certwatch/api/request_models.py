"""JSON request bodies for owner and asset writes."""

from pydantic import BaseModel

from certwatch.domain.asset import AssetUpdate, NewAsset


class OwnerCreateRequest(BaseModel):
    name: str
    email: str


class AssetWriteRequest(BaseModel):
    name: str
    asset_type: str
    environment: str
    expiry_date: str
    owner_id: int
    service_name: str
    notes: str = ""


def new_asset_from_request(payload: AssetWriteRequest) -> NewAsset:
    return NewAsset(**payload.model_dump())


def asset_update_from_request(payload: AssetWriteRequest) -> AssetUpdate:
    return AssetUpdate(**payload.model_dump())
