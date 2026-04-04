from pydantic import BaseModel
from app.models.enums import SpotType


class SpotCreate(BaseModel):
    spot_number: int
    spot_type: SpotType


class SpotBulkCreate(BaseModel):
    spots: list[SpotCreate]


class SpotRead(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    floor_number: int
    spot_number: int
    spot_type: SpotType
    is_active: bool


class SpotTypeCount(BaseModel):
    total: int
    available: int


class FloorAvailability(BaseModel):
    floor_number: int
    total: int
    available: int
    by_type: dict[str, SpotTypeCount]


class LotAvailability(BaseModel):
    lot_id: int
    floors: list[FloorAvailability]
