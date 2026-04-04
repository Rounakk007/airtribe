"""
API-level integration tests (SQLite in-memory, via TestClient).
"""


def _create_lot_with_spots(client):
    lot = client.post("/api/v1/lots", json={"name": "City Lot", "address": "123 Main St"}).json()
    lot_id = lot["id"]

    floor = client.post(f"/api/v1/lots/{lot_id}/floors", json={"floor_number": 0, "display_name": "Ground"}).json()
    floor_id = floor["id"]

    client.post(
        f"/api/v1/lots/{lot_id}/floors/{floor_id}/spots",
        json={
            "spots": [
                {"spot_number": 1, "spot_type": "small"},
                {"spot_number": 2, "spot_type": "medium"},
                {"spot_number": 3, "spot_type": "large"},
            ]
        },
    )
    return lot_id


def test_create_lot(client):
    r = client.post("/api/v1/lots", json={"name": "Test Lot"})
    assert r.status_code == 201
    assert r.json()["name"] == "Test Lot"


def test_checkin_and_checkout(client):
    lot_id = _create_lot_with_spots(client)

    # Check in a car
    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "KA01AB1234", "vehicle_type": "car"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["spot"]["spot_type"] == "medium"
    ticket_id = body["ticket_id"]

    # Check out
    r = client.post(f"/api/v1/checkout/{ticket_id}")
    assert r.status_code == 200
    receipt = r.json()
    assert receipt["license_plate"] == "KA01AB1234"
    assert receipt["fee_charged"] is not None
    assert receipt["duration_hours"] >= 1


def test_double_checkin_rejected(client):
    lot_id = _create_lot_with_spots(client)

    client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "DOUBLE01", "vehicle_type": "car"},
    )
    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "DOUBLE01", "vehicle_type": "car"},
    )
    assert r.status_code == 409


def test_no_spot_available(client):
    lot_id = _create_lot_with_spots(client)

    # Fill the only large spot with a bus
    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "BUS001", "vehicle_type": "bus"},
    )
    assert r.status_code == 201

    # Second bus should fail
    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "BUS002", "vehicle_type": "bus"},
    )
    assert r.status_code == 409


def test_availability_endpoint(client):
    lot_id = _create_lot_with_spots(client)

    r = client.get(f"/api/v1/lots/{lot_id}/availability")
    assert r.status_code == 200
    data = r.json()
    assert data["lot_id"] == lot_id
    floor = data["floors"][0]
    assert floor["total"] == 3
    assert floor["available"] == 3


def test_checkout_already_completed(client):
    lot_id = _create_lot_with_spots(client)

    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "CAR99", "vehicle_type": "car"},
    )
    ticket_id = r.json()["ticket_id"]

    client.post(f"/api/v1/checkout/{ticket_id}")
    r = client.post(f"/api/v1/checkout/{ticket_id}")
    assert r.status_code == 409


def test_vehicle_history(client):
    lot_id = _create_lot_with_spots(client)

    r = client.post(
        "/api/v1/checkin",
        json={"lot_id": lot_id, "license_plate": "HIST01", "vehicle_type": "motorcycle"},
    )
    ticket_id = r.json()["ticket_id"]
    client.post(f"/api/v1/checkout/{ticket_id}")

    r = client.get("/api/v1/vehicles/HIST01/history")
    assert r.status_code == 200
    assert len(r.json()) == 1
