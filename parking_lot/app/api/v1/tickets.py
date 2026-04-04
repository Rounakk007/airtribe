from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.ticket import Ticket
from app.repositories.ticket_repo import get_vehicle_history
from app.schemas.ticket import CheckInRequest, CheckInResponse, CheckOutResponse, TicketRead
from app.services.parking_service import checkin, checkout

router = APIRouter(tags=["tickets"])


@router.post("/checkin", response_model=CheckInResponse, status_code=status.HTTP_201_CREATED)
def check_in(body: CheckInRequest, db: Session = Depends(get_db)):
    return checkin(db, body)


@router.post("/checkout/{ticket_id}", response_model=CheckOutResponse)
def check_out(ticket_id: int, db: Session = Depends(get_db)):
    return checkout(db, ticket_id)


@router.get("/tickets/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found.")
    return ticket


@router.get("/vehicles/{license_plate}/history", response_model=list[TicketRead])
def vehicle_history(license_plate: str, db: Session = Depends(get_db)):
    return get_vehicle_history(db, license_plate)
