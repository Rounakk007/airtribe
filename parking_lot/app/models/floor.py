from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Floor(Base):
    __tablename__ = "floors"

    id = Column(Integer, primary_key=True, index=True)
    lot_id = Column(Integer, ForeignKey("parking_lots.id", ondelete="CASCADE"), nullable=False)
    floor_number = Column(Integer, nullable=False)  # 0 = ground floor
    display_name = Column(String(50))               # e.g. "Ground Floor", "Level 1"

    lot = relationship("ParkingLot", back_populates="floors")
    spots = relationship("ParkingSpot", back_populates="floor", order_by="ParkingSpot.spot_number")

    __table_args__ = (UniqueConstraint("lot_id", "floor_number", name="uq_floor_per_lot"),)
