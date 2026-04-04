from sqlalchemy import Column, Integer, ForeignKey, Enum, DateTime, Numeric, Index, func
from sqlalchemy.orm import relationship

from app.database import Base
from app.models.enums import TicketStatus


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    spot_id = Column(Integer, ForeignKey("parking_spots.id"), nullable=False)
    status = Column(Enum(TicketStatus), nullable=False, default=TicketStatus.ACTIVE)
    checked_in_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    checked_out_at = Column(DateTime(timezone=True), nullable=True)
    fee_charged = Column(Numeric(10, 2), nullable=True)  # NULL until checkout

    vehicle = relationship("Vehicle", back_populates="tickets")
    spot = relationship("ParkingSpot", back_populates="tickets")

    __table_args__ = (
        # Hot path: availability check (unoccupied spots query)
        Index("ix_tickets_spot_active", "spot_id", "status"),
        # Hot path: prevent double check-in
        Index("ix_tickets_vehicle_active", "vehicle_id", "status"),
    )
