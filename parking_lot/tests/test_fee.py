from datetime import datetime, timezone, timedelta
from decimal import Decimal

import pytest

from app.models.enums import VehicleType
from app.services.fee import calculate_fee


def ts(offset_seconds: int = 0) -> datetime:
    base = datetime(2026, 4, 4, 10, 0, 0, tzinfo=timezone.utc)
    return base + timedelta(seconds=offset_seconds)


def test_exact_one_hour():
    fee, hours = calculate_fee(VehicleType.CAR, ts(0), ts(3600))
    assert hours == 1
    assert fee == Decimal("50.00")


def test_partial_hour_rounds_up():
    # 1 hour 1 second → billed as 2 hours
    fee, hours = calculate_fee(VehicleType.CAR, ts(0), ts(3601))
    assert hours == 2
    assert fee == Decimal("100.00")


def test_minimum_charge_applied():
    # 30 seconds → still 1 hour minimum
    fee, hours = calculate_fee(VehicleType.MOTORCYCLE, ts(0), ts(30))
    assert hours == 1
    assert fee == Decimal("20.00")


def test_bus_rate():
    fee, hours = calculate_fee(VehicleType.BUS, ts(0), ts(7200))
    assert hours == 2
    assert fee == Decimal("200.00")


def test_negative_duration_raises():
    with pytest.raises(ValueError):
        calculate_fee(VehicleType.CAR, ts(3600), ts(0))
