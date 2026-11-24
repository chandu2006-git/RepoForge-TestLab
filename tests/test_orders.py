"""Integration tests for the order endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.services.inventory_service import inventory_service
from app.services.order_service import order_service


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(get_settings(), "notifications_mode", "log")
    inventory_service.reset()
    order_service.reset()
    return TestClient(app)


def _order(sku="MUG-001", quantity=2, **extra):
    return {"customer_email": "sam@example.com", "items": [{"sku": sku, "quantity": quantity}], **extra}


def test_create_and_fetch_order(client):
    created = client.post("/orders", json=_order())
    assert created.status_code == 201
    body = created.json()
    assert body["subtotal"] == 24.0
    assert body["shipping"] == 7.5
    assert client.get(f"/orders/{body['order_id']}").json() == body


def test_order_reserves_stock(client):
    client.post("/orders", json=_order(quantity=3))
    assert client.get("/inventory/MUG-001").json()["available"] == 47


def test_insufficient_stock_is_rejected(client):
    response = client.post("/orders", json=_order(sku="CAP-003", quantity=6))
    assert response.status_code == 409


def test_unknown_sku(client):
    assert client.post("/orders", json=_order(sku="NOPE-999")).status_code == 404


def test_idempotency_key_replays_order(client):
    headers = {"Idempotency-Key": "abc-123"}
    first = client.post("/orders", json=_order(), headers=headers).json()
    second = client.post("/orders", json=_order(), headers=headers).json()
    assert first["order_id"] == second["order_id"]
