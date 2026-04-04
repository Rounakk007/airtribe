"""
Fee calculation engine.

Rules:
- Duration rounded up to the nearest whole hour (ceiling).
- Minimum charge: MIN_HOURS (default 1 hour).
- Rate per vehicle type defined in config.
"""

import math
from datetime import datetime, timezone
from decimal import Decimal

from app.config import settings
from app.models.enums import VehicleType

HOURLY_RATES: dict[VehicleType, Decimal] = {
    VehicleType.MOTORCYCLE: settings.RATE_MOTORCYCLE,
    VehicleType.CAR: settings.RATE_CAR,
    VehicleType.BUS: settings.RATE_BUS,
}


def calculate_fee(
    vehicle_type: VehicleType,
    checked_in_at: datetime,
    checked_out_at: datetime,
) -> tuple[Decimal, int]:
    """
    Returns (fee, billed_hours).
    Both datetimes must be timezone-aware.
    """
    duration_seconds = (checked_out_at - checked_in_at).total_seconds()
    if duration_seconds < 0:
        raise ValueError("checked_out_at must be after checked_in_at")

    hours = max(math.ceil(duration_seconds / 3600), settings.MIN_HOURS)
    rate = HOURLY_RATES[vehicle_type]
    fee = (rate * hours).quantize(Decimal("0.01"))
    return fee, hours
