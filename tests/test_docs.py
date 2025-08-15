from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_docs_and_openapi():
    r1 = client.get("/docs")
    assert r1.status_code == 200
    r2 = client.get("/openapi.json")
    assert r2.status_code == 200
    assert "paths" in r2.json()
