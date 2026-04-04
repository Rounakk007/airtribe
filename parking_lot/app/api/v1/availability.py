from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.parking_lot import ParkingLot
from app.repositories.spot_repo import get_lot_availability
from app.schemas.spot import LotAvailability

router = APIRouter(prefix="/lots", tags=["availability"])


@router.get("/{lot_id}/availability", response_model=LotAvailability)
def lot_availability(lot_id: int, db: Session = Depends(get_db)):
    lot = db.query(ParkingLot).filter(ParkingLot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lot not found.")
    return get_lot_availability(db, lot_id)
