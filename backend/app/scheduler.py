from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import HealthCheck, Service, ServiceStatus
from . import alerts, monitoring


def get_due_services(db: Session, now: datetime | None = None) -> list[Service]:
    now = now or datetime.utcnow()
    services = db.scalars(select(Service).where(Service.enabled.is_(True)).order_by(Service.id)).all()
    due: list[Service] = []
    for service in services:
        latest = db.scalars(
            select(HealthCheck)
            .where(HealthCheck.service_id == service.id)
            .order_by(HealthCheck.checked_at.desc(), HealthCheck.id.desc())
        ).first()
        if latest is None or now >= latest.checked_at + timedelta(seconds=service.interval_seconds):
            due.append(service)
    return due


async def run_scheduled_checks(db: Session, now: datetime | None = None) -> int:
    checked_count = 0
    for service in get_due_services(db, now):
        result = await monitoring.perform_http_check(service)
        await alerts.notify_status_change(service, result, service.status)
        db.add(HealthCheck(
            service_id=service.id,
            status=result.status,
            response_time_ms=result.response_time_ms,
            http_status_code=result.http_status_code,
            error_message=result.error_message,
        ))
        service.status = result.status
        service.consecutive_failures = service.consecutive_failures + 1 if result.status == ServiceStatus.DOWN else 0
        checked_count += 1
    db.commit()
    return checked_count
