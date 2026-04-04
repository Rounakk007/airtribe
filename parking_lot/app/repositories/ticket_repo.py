from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.vehicle import Vehicle


def get_vehicle_history(db: Session, license_plate: str) -> list[Ticket]:
    return (
        db.query(Ticket)
        .join(Vehicle)
        .filter(Vehicle.license_plate == license_plate)
        .order_by(Ticket.checked_in_at.desc())
        .all()
    )
