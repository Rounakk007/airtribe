from sqlalchemy import Column, Integer, Boolean, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base
from app.models.enums import SpotType


class ParkingSpot(Base):
    __tablename__ = "parking_spots"

    id = Column(Integer, primary_key=True, index=True)
    floor_id = Column(Integer, ForeignKey("floors.id", ondelete="CASCADE"), nullable=False)
    spot_number = Column(Integer, nullable=False)
    spot_type = Column(Enum(SpotType), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    floor = relationship("Floor", back_populates="spots")
    tickets = relationship("Ticket", back_populates="spot")

    __table_args__ = (UniqueConstraint("floor_id", "spot_number", name="uq_spot_per_floor"),)
