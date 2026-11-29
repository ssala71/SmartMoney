from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import monitoring
from app.database import Base
from app.models import HealthCheck, Service, ServiceStatus
from app.scheduler import get_due_services, run_scheduled_checks


engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)


def setup_function():
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


def test_due_services_only_include_enabled_and_elapsed_services():
    now = datetime(2026, 1, 1, 12, 0, 0)
    with Session(engine) as db:
        no_history = Service(name="No history", url="https://example.com", interval_seconds=60)
        recent = Service(name="Recent", url="https://example.com", interval_seconds=60)
        old = Service(name="Old", url="https://example.com", interval_seconds=60)
        disabled = Service(name="Disabled", url="https://example.com", enabled=False)
        db.add_all([no_history, recent, old, disabled])
        db.flush()
        db.add_all([
            HealthCheck(service_id=recent.id, status=ServiceStatus.HEALTHY, checked_at=now - timedelta(seconds=30)),
            HealthCheck(service_id=old.id, status=ServiceStatus.HEALTHY, checked_at=now - timedelta(seconds=90)),
        ])
        db.commit()
        assert [service.name for service in get_due_services(db, now)] == ["No history", "Old"]


@pytest.mark.anyio
async def test_scheduled_job_records_checks(monkeypatch):
    async def healthy(_service):
        return monitoring.CheckResult(ServiceStatus.HEALTHY, 15.0, 200)

    monkeypatch.setattr(monitoring, "perform_http_check", healthy)
    with Session(engine) as db:
        db.add(Service(name="Due", url="https://example.com"))
        db.commit()
        assert await run_scheduled_checks(db, datetime(2026, 1, 1, 12, 0, 0)) == 1
        assert db.query(HealthCheck).count() == 1
