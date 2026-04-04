from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel
from app.models.enums import VehicleType, TicketStatus


class CheckInRequest(BaseModel):
    lot_id: int
    license_plate: str
    vehicle_type: VehicleType
    owner_name: str | None = None


class SpotInfo(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    floor_number: int
    spot_number: int
    spot_type: str


class CheckInResponse(BaseModel):
    ticket_id: int
    spot: SpotInfo
    checked_in_at: datetime
    status: TicketStatus


class CheckOutResponse(BaseModel):
    ticket_id: int
    license_plate: str
    vehicle_type: VehicleType
    checked_in_at: datetime
    checked_out_at: datetime
    duration_hours: int
    fee_charged: Decimal


class TicketRead(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    status: TicketStatus
    checked_in_at: datetime
    checked_out_at: datetime | None
    fee_charged: Decimal | None
