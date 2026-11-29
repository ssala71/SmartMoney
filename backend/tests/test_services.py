from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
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


def service_payload():
    return {"name": "Example API", "url": "https://example.com/health"}


def test_service_crud_flow():
    created = client.post("/api/services", json=service_payload())
    assert created.status_code == 201
    service_id = created.json()["id"]
    assert created.json()["status"] == "unknown"

    listed = client.get("/api/services")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    fetched = client.get(f"/api/services/{service_id}")
    assert fetched.status_code == 200

    updated = client.patch(f"/api/services/{service_id}", json={"enabled": False})
    assert updated.status_code == 200
    assert updated.json()["enabled"] is False

    deleted = client.delete(f"/api/services/{service_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/services/{service_id}").status_code == 404


def test_service_validation_and_missing_service():
    invalid = client.post("/api/services", json={"name": "", "url": "not-a-url"})
    assert invalid.status_code == 422
    assert client.get("/api/services/999").status_code == 404
