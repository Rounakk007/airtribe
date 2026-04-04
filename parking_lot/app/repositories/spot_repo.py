"""
Read-side queries: availability aggregation.
"""

from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.models.enums import SpotType, TicketStatus
from app.models.floor import Floor
from app.models.spot import ParkingSpot
from app.models.ticket import Ticket
from app.schemas.spot import FloorAvailability, LotAvailability, SpotTypeCount


def get_lot_availability(db: Session, lot_id: int) -> LotAvailability:
    """
    Returns real-time availability grouped by floor and spot type.
    Single aggregation query — no row-level locking needed for reads.
    """
    # Occupied spot ids (active tickets)
    occupied = (
        db.query(Ticket.spot_id)
        .filter(Ticket.status == TicketStatus.ACTIVE)
        .subquery()
    )

    rows = (
        db.query(
            Floor.floor_number,
            ParkingSpot.spot_type,
            func.count(ParkingSpot.id).label("total"),
            func.sum(
                case((ParkingSpot.id.notin_(occupied), 1), else_=0)
            ).label("available"),
        )
        .join(Floor, ParkingSpot.floor_id == Floor.id)
        .filter(Floor.lot_id == lot_id, ParkingSpot.is_active == True)
        .group_by(Floor.floor_number, ParkingSpot.spot_type)
        .order_by(Floor.floor_number.asc())
        .all()
    )

    # Aggregate into response schema
    floors: dict[int, dict] = {}
    for floor_number, spot_type, total, available in rows:
        available = available or 0
        if floor_number not in floors:
            floors[floor_number] = {"total": 0, "available": 0, "by_type": {}}
        floors[floor_number]["total"] += total
        floors[floor_number]["available"] += available
        floors[floor_number]["by_type"][spot_type] = SpotTypeCount(
            total=total, available=available
        )

    return LotAvailability(
        lot_id=lot_id,
        floors=[
            FloorAvailability(
                floor_number=fn,
                total=data["total"],
                available=data["available"],
                by_type=data["by_type"],
            )
            for fn, data in sorted(floors.items())
        ],
    )
