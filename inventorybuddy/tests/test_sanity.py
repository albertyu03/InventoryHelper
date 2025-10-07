from fastapi.testclient import TestClient
from inventorybuddy.app import app

client = TestClient(app)

#preliminary test
def test_healthz():
    resp = client.get("/healthz")
    assert resp.status_code == 200 
    assert resp.json() == {"status": "ok"}