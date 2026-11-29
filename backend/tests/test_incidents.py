from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_incidents_endpoint_returns_a_list():
    response = client.get("/api/incidents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
