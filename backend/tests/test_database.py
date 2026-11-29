from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import HealthCheck, Incident, Service, ServiceStatus


def test_database_contains_required_tables():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    assert set(inspect(engine).get_table_names()) == {"services", "health_checks", "incidents"}


def test_service_defaults_and_relationships():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    service = Service(name="Example", url="https://example.com")
    session.add(service)
    session.commit()
    session.refresh(service)
    assert service.status == ServiceStatus.UNKNOWN
    assert service.enabled is True
    assert service.consecutive_failures == 0
    session.close()
