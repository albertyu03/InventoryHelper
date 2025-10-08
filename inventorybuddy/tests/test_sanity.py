import pytest
from fastapi.testclient import TestClient
from inventorybuddy.app import app
from inventorybuddy.core import db as dbmod

@pytest.fixture
def client(tmp_path, monkeypatch): # create new db version for this test
    monkeypatch.setattr(dbmod, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c

#preliminary test
def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200 
    assert resp.json() == {"status": "ok"}