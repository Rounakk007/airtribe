from datetime import datetime
from pydantic import BaseModel


class LotCreate(BaseModel):
    name: str
    address: str | None = None


class LotRead(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    name: str
    address: str | None
    created_at: datetime


class FloorCreate(BaseModel):
    floor_number: int
    display_name: str | None = None


class FloorRead(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    floor_number: int
    display_name: str | None
