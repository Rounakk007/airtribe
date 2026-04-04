from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.floor import Floor
from app.models.parking_lot import ParkingLot
from app.models.spot import ParkingSpot
from app.schemas.lot import FloorCreate, FloorRead, LotCreate, LotRead
from app.schemas.spot import SpotBulkCreate, SpotRead

router = APIRouter(prefix="/lots", tags=["lots"])


@router.post("", response_model=LotRead, status_code=status.HTTP_201_CREATED)
def create_lot(body: LotCreate, db: Session = Depends(get_db)):
    lot = ParkingLot(name=body.name, address=body.address)
    db.add(lot)
    db.commit()
    db.refresh(lot)
    return lot


@router.get("/{lot_id}", response_model=LotRead)
def get_lot(lot_id: int, db: Session = Depends(get_db)):
    lot = db.query(ParkingLot).filter(ParkingLot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lot not found.")
    return lot


@router.post(
    "/{lot_id}/floors",
    response_model=FloorRead,
    status_code=status.HTTP_201_CREATED,
)
def add_floor(lot_id: int, body: FloorCreate, db: Session = Depends(get_db)):
    lot = db.query(ParkingLot).filter(ParkingLot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lot not found.")

    existing = (
        db.query(Floor)
        .filter(Floor.lot_id == lot_id, Floor.floor_number == body.floor_number)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Floor {body.floor_number} already exists in this lot.",
        )

    floor = Floor(lot_id=lot_id, floor_number=body.floor_number, display_name=body.display_name)
    db.add(floor)
    db.commit()
    db.refresh(floor)
    return floor


@router.post(
    "/{lot_id}/floors/{floor_id}/spots",
    response_model=list[SpotRead],
    status_code=status.HTTP_201_CREATED,
)
def add_spots(
    lot_id: int, floor_id: int, body: SpotBulkCreate, db: Session = Depends(get_db)
):
    floor = (
        db.query(Floor)
        .filter(Floor.id == floor_id, Floor.lot_id == lot_id)
        .first()
    )
    if not floor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Floor not found.")

    spots = []
    for s in body.spots:
        spot = ParkingSpot(
            floor_id=floor_id, spot_number=s.spot_number, spot_type=s.spot_type
        )
        db.add(spot)
        spots.append(spot)

    db.commit()
    for spot in spots:
        db.refresh(spot)

    return [
        SpotRead(
            id=spot.id,
            floor_number=floor.floor_number,
            spot_number=spot.spot_number,
            spot_type=spot.spot_type,
            is_active=spot.is_active,
        )
        for spot in spots
    ]
