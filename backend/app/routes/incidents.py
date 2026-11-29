from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Incident
from ..schemas import IncidentRead

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentRead])
def list_incidents(
    active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    statement = select(Incident).order_by(Incident.started_at.desc(), Incident.id.desc())
    if active is True:
        statement = statement.where(Incident.resolved_at.is_(None))
    elif active is False:
        statement = statement.where(Incident.resolved_at.is_not(None))
    return db.scalars(statement).all()
