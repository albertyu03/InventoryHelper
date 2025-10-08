import pytest
from fastapi.testclient import TestClient
from inventorybuddy.app import app
from inventorybuddy.core import db as dbmod


@pytest.fixture(scope="function")
def client(tmp_path, monkeypatch): # create new db version for this test
    monkeypatch.setattr(dbmod, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c

# testing addition
def seed_item(client, sku, price, qty, reorder):
    body = {"sku": sku, "name": sku, "price_cents": price, "quantity": qty, "reorder_threshold": reorder}
    resp = client.post("/v1/items", json=body)
    assert resp.status_code == 201

def test_restock(client):
    # initial stocking: A should be low stock
    seed_item(client, "item_A", 100, qty=2, reorder=5)
    seed_item(client, "item_B", 200, qty=10, reorder=5)

    resp = client.get("/v1/low-stock")
    assert resp.status_code == 200
    assert resp.json()["count"] == 1
    assert resp.json()["items"][0]["sku"] == "item_A"

    # now restock A
    resp = client.post("/v1/restock", json={"sku":"item_A", "qty":5})
    assert resp.status_code == 200
    assert resp.json()["new_quantity"] == 7

    # shouldn't be in low stock anymore
    resp = client.get("/v1/low-stock")
    assert resp.status_code == 200
    assert resp.json()["count"] == 0

def test_override(client):
    seed_item(client, "over_item", 100, qty=7, reorder=2)
    resp = client.get("/v1/low-stock?threshold=10") # override threshold to 10
    assert resp.status_code == 200
    low_stock_items = []
    in_items = False
    for item in resp.json()["items"]:
        if(item["sku"] == "over_item"):
            in_items = True
    assert in_items