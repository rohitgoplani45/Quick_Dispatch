import pytest

from app import BikePartner, CyclePartner, create_app


@pytest.fixture
def client():
    app = create_app([
        BikePartner("Bike", (0, 0)),
        CyclePartner("Cycle", (10, 0)),
    ])
    app.config.update(TESTING=True)
    return app.test_client()


def test_add_order_returns_created_order(client):
    response = client.post("/api/orders", json={
        "order_id": "A1",
        "items": "Books",
        "location": [1, 2],
    })

    assert response.status_code == 201
    assert response.json["order"]["order_id"] == "A1"


def test_invalid_order_returns_400(client):
    response = client.post("/api/orders", json={
        "order_id": "A1",
        "items": "Books",
        "location": [1],
    })

    assert response.status_code == 400


def test_dispatch_assigns_nearest_free_partner(client):
    client.post("/api/orders", json={
        "order_id": "A1",
        "items": "Books",
        "location": [9, 0],
    })

    response = client.post("/api/dispatch")

    assert response.status_code == 200
    assert response.json["partner"] == "Cycle"


def test_dispatch_returns_conflict_when_queue_is_empty(client):
    response = client.post("/api/dispatch")

    assert response.status_code == 409


def test_complete_order_updates_stats(client):
    client.post("/api/orders", json={
        "order_id": "A1",
        "items": "Books",
        "location": [1, 2],
        "deadline_minutes": 0,
    })
    client.post("/api/dispatch")

    response = client.post("/api/orders/A1/complete")
    stats = client.get("/api/stats")

    assert response.status_code == 200
    assert stats.json["completed_deliveries"] == 1
    assert stats.json["active_deliveries"] == 0
    assert "A1" in stats.json["late_orders"]
