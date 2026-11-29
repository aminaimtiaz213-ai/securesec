"""Incident management routes."""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.audit import log_action
from app.dependencies import get_current_user, require_roles
from app.database import get_db
from app.models import Incident, User
from app.schemas import IncidentCreate, IncidentResponse, IncidentUpdate

router = APIRouter(prefix="/incidents", tags=["Incident Management"])


@router.get("", response_model=List[IncidentResponse])
def list_incidents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Incident).order_by(Incident.created_at.desc()).all()


@router.post("", response_model=IncidentResponse, status_code=201)
def create_incident(data: IncidentCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    inc = Incident(title=data.title, description=data.description, severity=data.severity, reported_by=user.id)
    db.add(inc)
    db.commit()
    db.refresh(inc)
    log_action(db, user.id, "CREATE", "incident", str(inc.id))
    return inc


@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: int,
    data: IncidentUpdate,
    user: User = Depends(require_roles("Admin", "Security Analyst")),
    db: Session = Depends(get_db),
):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Not found")
    if data.status:
        inc.status = data.status
        if data.status == "Resolved":
            inc.resolved_at = datetime.utcnow()
    if data.assigned_to is not None:
        inc.assigned_to = data.assigned_to
    if data.resolution_notes:
        inc.resolution_notes = data.resolution_notes
    db.commit()
    db.refresh(inc)
    log_action(db, user.id, "UPDATE", "incident", str(incident_id))
    return inc
