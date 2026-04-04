"""
Spot allocation service.

Strategy: nearest-first — lowest floor number, then lowest spot number.
Concurrency: SELECT FOR UPDATE SKIP LOCKED ensures two simultaneous check-ins
never receive the same spot, without application-level locks.
"""

from sqlalchemy.orm import Session

from app.models.enums import VehicleType, SpotType, TicketStatus
from app.models.floor import Floor
from app.models.spot import ParkingSpot
from app.models.ticket import Ticket

# Which spot types can accommodate each vehicle type (ordered: tightest fit first)
VEHICLE_SPOT_COMPATIBILITY: dict[VehicleType, list[SpotType]] = {
    VehicleType.MOTORCYCLE: [SpotType.SMALL, SpotType.MEDIUM, SpotType.LARGE],
    VehicleType.CAR: [SpotType.MEDIUM, SpotType.LARGE],
    VehicleType.BUS: [SpotType.LARGE],
}


def find_and_lock_spot(
    db: Session, lot_id: int, vehicle_type: VehicleType
) -> ParkingSpot | None:
    """
    Find the nearest available compatible spot and lock it for the current transaction.
    Returns None if no spot is available.
    Must be called inside an open transaction that will commit shortly after.
    """
    compatible_types = VEHICLE_SPOT_COMPATIBILITY[vehicle_type]

    # Subquery: IDs of spots that currently have an active ticket (occupied)
    occupied_spot_ids = (
        db.query(Ticket.spot_id).filter(Ticket.status == TicketStatus.ACTIVE).subquery()
    )

    return (
        db.query(ParkingSpot)
        .join(Floor, ParkingSpot.floor_id == Floor.id)
        .filter(
            Floor.lot_id == lot_id,
            ParkingSpot.is_active == True,
            ParkingSpot.spot_type.in_(compatible_types),
            ParkingSpot.id.notin_(occupied_spot_ids),
        )
        .order_by(Floor.floor_number.asc(), ParkingSpot.spot_number.asc())
        .limit(1)
        .with_for_update(skip_locked=True)
        .first()
    )
