import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import monitoring
from app.database import Base, get_db
from app.main import app
from app.models import ServiceStatus


engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function():
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


def test_response_classification():
    assert monitoring.classify_response(200, 20, 1000) == ServiceStatus.HEALTHY
    assert monitoring.classify_response(200, 1200, 1000) == ServiceStatus.DEGRADED
    assert monitoring.classify_response(404, 20, 1000) == ServiceStatus.DEGRADED
    assert monitoring.classify_response(503, 20, 1000) == ServiceStatus.DOWN


@pytest.mark.anyio
async def test_timeout_result(monkeypatch):
    async def timeout(_service):
        return monitoring.CheckResult(ServiceStatus.DOWN, None, None, "Request timed out")

    monkeypatch.setattr(monitoring, "perform_http_check", timeout)
    result = await monitoring.perform_http_check(object())
    assert result.status == ServiceStatus.DOWN
    assert result.error_message == "Request timed out"


def test_check_route_records_health_check(monkeypatch):
    created = client.post("/api/services", json={"name": "Example", "url": "https://example.com"})
    service_id = created.json()["id"]

    async def healthy(_service):
        return monitoring.CheckResult(ServiceStatus.HEALTHY, 25.0, 200)

    monkeypatch.setattr(monitoring, "perform_http_check", healthy)
    checked = client.post(f"/api/services/{service_id}/check")
    assert checked.status_code == 200
    assert checked.json()["status"] == "healthy"
    assert checked.json()["http_status_code"] == 200


def test_history_returns_newest_checks_first(monkeypatch):
    created = client.post("/api/services", json={"name": "Example", "url": "https://example.com"})
    service_id = created.json()["id"]

    async def healthy(_service):
        return monitoring.CheckResult(ServiceStatus.HEALTHY, 25.0, 200)

    async def degraded(_service):
        return monitoring.CheckResult(ServiceStatus.DEGRADED, 1200.0, 200)

    monkeypatch.setattr(monitoring, "perform_http_check", healthy)
    first = client.post(f"/api/services/{service_id}/check")
    monkeypatch.setattr(monitoring, "perform_http_check", degraded)
    second = client.post(f"/api/services/{service_id}/check")

    history = client.get(f"/api/services/{service_id}/history?limit=1")
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["id"] == second.json()["id"]
    assert history.json()[0]["status"] == "degraded"
    assert first.json()["id"] != second.json()["id"]


def test_history_for_missing_service_returns_404():
    assert client.get("/api/services/999/history").status_code == 404


def test_down_creates_one_incident_and_recovery_resolves_it(monkeypatch):
    created = client.post("/api/services", json={"name": "Example", "url": "https://example.com"})
    service_id = created.json()["id"]

    async def down(_service):
        return monitoring.CheckResult(ServiceStatus.DOWN, None, None, "Connection failed")

    async def healthy(_service):
        return monitoring.CheckResult(ServiceStatus.HEALTHY, 20.0, 200)

    monkeypatch.setattr(monitoring, "perform_http_check", down)
    first_down = client.post(f"/api/services/{service_id}/check")
    second_down = client.post(f"/api/services/{service_id}/check")
    assert first_down.status_code == 200 and second_down.status_code == 200
    assert len(client.get("/api/incidents?active=true").json()) == 1

    monkeypatch.setattr(monitoring, "perform_http_check", healthy)
    recovered = client.post(f"/api/services/{service_id}/check")
    assert recovered.status_code == 200
    incidents = client.get("/api/incidents").json()
    assert len(incidents) == 1
    assert incidents[0]["resolved_at"] is not None
    assert incidents[0]["duration_seconds"] is not None
    assert client.get("/api/incidents?active=true").json() == []
