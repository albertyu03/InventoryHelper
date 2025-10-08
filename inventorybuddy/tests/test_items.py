from fastapi.testclient import TestClient
from inventorybuddy.app import app

client = TestClient(app)

def test_item_post():
    resp = client.post("/v1/items", json = {
        "sku": "test1", "name": "Test", "price_cents": 100, "quantity": 1
    })
    assert resp.status_code == 201
    resp = client.get("/v1/items/test1")
    assert resp.status_code == 201
    resp = client.patch("/v1/items/test1", json={"price_cents": 150})
    assert resp.json()["price_cents"] == 200
    resp = client.delete("/v1/items/test1")
    assert resp.status_code == 204
