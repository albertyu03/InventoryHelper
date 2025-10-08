import pytest
from fastapi.testclient import TestClient
from inventorybuddy.app import app
from inventorybuddy.core import db as dbmod

@pytest.fixture
def client(tmp_path, monkeypatch): # create new db version for this test
    monkeypatch.setattr(dbmod, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c

# testing addition
def seed_item(client, sku="RED-BALL", price=500, qty=3):
    body = {sku: sku, "name": "ball", "price_cents": price, "quantity": qty, "reorder_threshold": 5}
    resp = client.post("/v1/items", json=body)
    assert resp.status_code == 201

def test_create_order_decr_stock(client):
    seed_item(client, qty=5)
    resp = client.post("/v1/orders", json={"sku": "RED-BALL", "qty": 2}) # sell price 1k, new qty 3
    assert resp.status_code == 201
    order = resp.json()
    assert order["total_cents"] == 1000

    resp = client.get("/v1/items/RED-BALL")
    assert resp.status_code == 200 
    assert resp.json()["quantity"] == 3

def test_conflict(client):
    seed_item(client, qty=1)
    resp = client.post("/v1/orders", json={"sku": "RED-BALL", "qty": 2})
    assert resp.status_code == 409 
    err = resp.json()["detail"]
    assert err["error"] == "insufficient stock"
    assert err["available"] == 1
    assert err["needed"] == 2
