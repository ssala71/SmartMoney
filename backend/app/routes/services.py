from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from .. import alerts, monitoring
from ..models import HealthCheck, Incident, Service, ServiceStatus
from ..schemas import HealthCheckRead, ServiceCreate, ServiceRead, ServiceUpdate

router = APIRouter(prefix="/api/services", tags=["services"])


@router.post("", response_model=ServiceRead, status_code=status.HTTP_201_CREATED)
def create_service(payload: ServiceCreate, db: Session = Depends(get_db)):
    service = Service(**payload.model_dump(mode="json"))
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.get("", response_model=list[ServiceRead])
def list_services(db: Session = Depends(get_db)):
    return db.scalars(select(Service).order_by(Service.id)).all()


def get_service_or_404(service_id: int, db: Session) -> Service:
    service = db.get(Service, service_id)
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")
    return service


@router.get("/{service_id}", response_model=ServiceRead)
def get_service(service_id: int, db: Session = Depends(get_db)):
    return get_service_or_404(service_id, db)


@router.patch("/{service_id}", response_model=ServiceRead)
def update_service(service_id: int, payload: ServiceUpdate, db: Session = Depends(get_db)):
    service = get_service_or_404(service_id, db)
    for field, value in payload.model_dump(mode="json", exclude_unset=True).items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: int, db: Session = Depends(get_db)):
    service = get_service_or_404(service_id, db)
    db.delete(service)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{service_id}/history", response_model=list[HealthCheckRead])
def service_history(
    service_id: int,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    get_service_or_404(service_id, db)
    statement = (
        select(HealthCheck)
        .where(HealthCheck.service_id == service_id)
        .order_by(HealthCheck.checked_at.desc(), HealthCheck.id.desc())
        .limit(limit)
    )
    return db.scalars(statement).all()


@router.post("/{service_id}/check", response_model=HealthCheckRead)
async def check_service(service_id: int, db: Session = Depends(get_db)):
    service = get_service_or_404(service_id, db)
    result = await monitoring.perform_http_check(service)
    previous_status = service.status
    await alerts.notify_status_change(service, result, previous_status)
    health_check = HealthCheck(
        service_id=service.id,
        status=result.status,
        response_time_ms=result.response_time_ms,
        http_status_code=result.http_status_code,
        error_message=result.error_message,
    )
    service.status = result.status
    if result.status == ServiceStatus.DOWN:
        service.consecutive_failures += 1
    else:
        service.consecutive_failures = 0
    active_incident = db.scalars(
        select(Incident)
        .where(Incident.service_id == service.id, Incident.resolved_at.is_(None))
        .order_by(Incident.started_at.desc())
    ).first()
    if result.status == ServiceStatus.DOWN and active_incident is None:
        db.add(Incident(service_id=service.id, reason=result.error_message or "Health check failed"))
    elif result.status != ServiceStatus.DOWN and previous_status == ServiceStatus.DOWN and active_incident is not None:
        resolved_at = datetime.utcnow()
        active_incident.resolved_at = resolved_at
        active_incident.duration_seconds = (resolved_at - active_incident.started_at).total_seconds()
    db.add(health_check)
    db.commit()
    db.refresh(health_check)
    return health_check
