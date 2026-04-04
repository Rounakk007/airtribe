from app.models.enums import VehicleType, SpotType
from app.models.floor import Floor
from app.models.parking_lot import ParkingLot
from app.models.spot import ParkingSpot
from app.services.allocation import find_and_lock_spot, VEHICLE_SPOT_COMPATIBILITY


def _seed_lot(db, spot_configs: list[tuple[int, SpotType]]) -> int:
    """Create a lot with one floor and given spots. Returns lot_id."""
    lot = ParkingLot(name="Test Lot")
    db.add(lot)
    db.flush()
    floor = Floor(lot_id=lot.id, floor_number=0)
    db.add(floor)
    db.flush()
    for num, stype in spot_configs:
        db.add(ParkingSpot(floor_id=floor.id, spot_number=num, spot_type=stype))
    db.commit()
    return lot.id


def test_motorcycle_gets_small_spot_first(db):
    lot_id = _seed_lot(db, [(1, SpotType.SMALL), (2, SpotType.MEDIUM), (3, SpotType.LARGE)])
    spot = find_and_lock_spot(db, lot_id, VehicleType.MOTORCYCLE)
    assert spot is not None
    assert spot.spot_number == 1
    assert spot.spot_type == SpotType.SMALL


def test_car_skips_small_spot(db):
    lot_id = _seed_lot(db, [(1, SpotType.SMALL), (2, SpotType.MEDIUM)])
    spot = find_and_lock_spot(db, lot_id, VehicleType.CAR)
    assert spot is not None
    assert spot.spot_type == SpotType.MEDIUM


def test_bus_only_takes_large(db):
    lot_id = _seed_lot(db, [(1, SpotType.SMALL), (2, SpotType.MEDIUM), (3, SpotType.LARGE)])
    spot = find_and_lock_spot(db, lot_id, VehicleType.BUS)
    assert spot is not None
    assert spot.spot_type == SpotType.LARGE


def test_no_spot_returns_none(db):
    lot_id = _seed_lot(db, [(1, SpotType.SMALL)])
    spot = find_and_lock_spot(db, lot_id, VehicleType.BUS)
    assert spot is None


def test_compatibility_matrix_completeness():
    for vtype in VehicleType:
        assert vtype in VEHICLE_SPOT_COMPATIBILITY
        assert len(VEHICLE_SPOT_COMPATIBILITY[vtype]) > 0
