"""
Parking service: orchestrates check-in and check-out within a single DB transaction.
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.enums import TicketStatus
from app.models.floor import Floor
from app.models.ticket import Ticket
from app.models.vehicle import Vehicle
from app.schemas.ticket import CheckInRequest, CheckInResponse, CheckOutResponse, SpotInfo
from app.services.allocation import find_and_lock_spot
from app.services.fee import calculate_fee


def checkin(db: Session, req: CheckInRequest) -> CheckInResponse:
    # 1. Prevent double check-in for same vehicle
    existing = (
        db.query(Ticket)
        .join(Vehicle)
        .filter(
            Vehicle.license_plate == req.license_plate,
            Ticket.status == TicketStatus.ACTIVE,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Vehicle {req.license_plate!r} is already checked in (ticket #{existing.id}).",
        )

    # 2. Upsert vehicle
    vehicle = db.query(Vehicle).filter(Vehicle.license_plate == req.license_plate).first()
    if vehicle is None:
        vehicle = Vehicle(
            license_plate=req.license_plate,
            vehicle_type=req.vehicle_type,
            owner_name=req.owner_name,
        )
        db.add(vehicle)
        db.flush()  # get vehicle.id without committing
    else:
        # Update owner name if provided
        if req.owner_name:
            vehicle.owner_name = req.owner_name

    # 3. Find and lock a spot (still inside the same transaction)
    spot = find_and_lock_spot(db, req.lot_id, req.vehicle_type)
    if spot is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No available parking spot for this vehicle type.",
        )

    # 4. Create ticket
    now = datetime.now(tz=timezone.utc)
    ticket = Ticket(
        vehicle_id=vehicle.id,
        spot_id=spot.id,
        status=TicketStatus.ACTIVE,
        checked_in_at=now,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    db.refresh(spot)

    floor = db.query(Floor).filter(Floor.id == spot.floor_id).first()

    return CheckInResponse(
        ticket_id=ticket.id,
        spot=SpotInfo(
            id=spot.id,
            floor_number=floor.floor_number,
            spot_number=spot.spot_number,
            spot_type=spot.spot_type,
        ),
        checked_in_at=ticket.checked_in_at,
        status=ticket.status,
    )


def checkout(db: Session, ticket_id: int) -> CheckOutResponse:
    # 1. Fetch active ticket
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found.")
    if ticket.status != TicketStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ticket #{ticket_id} is already completed.",
        )

    # 2. Calculate fee
    now = datetime.now(tz=timezone.utc)
    vehicle = ticket.vehicle
    fee, hours = calculate_fee(vehicle.vehicle_type, ticket.checked_in_at, now)

    # 3. Close ticket
    ticket.checked_out_at = now
    ticket.fee_charged = fee
    ticket.status = TicketStatus.COMPLETED
    db.commit()

    return CheckOutResponse(
        ticket_id=ticket.id,
        license_plate=vehicle.license_plate,
        vehicle_type=vehicle.vehicle_type,
        checked_in_at=ticket.checked_in_at,
        checked_out_at=now,
        duration_hours=hours,
        fee_charged=fee,
    )
