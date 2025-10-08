import pytest
from fastapi.testclient import TestClient
from inventorybuddy.app import app
from inventorybuddy.core import db as dbmod

@pytest.fixture
def client(tmp_path, monkeypatch): # create new db version for this test
    monkeypatch.setattr(dbmod, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c

def test_item_post(client):
    resp = client.post("/v1/items", json = {
        "sku": "test1", "name": "Test", "price_cents": 100, "quantity": 1
    })
    assert resp.status_code == 201
    resp = client.get("/v1/items/test1")
    assert resp.status_code == 200
    assert resp.json()["price_cents"] == 100
    resp = client.patch("/v1/items/test1", json={"price_cents": 150})
    print(resp.json())
    assert resp.json()["price_cents"] == 150
    resp = client.delete("/v1/items/test1")
    assert resp.status_code == 204