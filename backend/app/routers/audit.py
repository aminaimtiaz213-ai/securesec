"""Audit logging routes."""

import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.dependencies import require_roles
from app.database import get_db
from app.models import AuditLog, User

router = APIRouter(prefix="/audit", tags=["Audit Logging"])


@router.get("")
def search_logs(
    q: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    user: User = Depends(require_roles("Admin", "Security Analyst")),
    db: Session = Depends(get_db),
):
    query = db.query(AuditLog).order_by(AuditLog.created_at.desc())
    if action:
        query = query.filter(AuditLog.action == action)
    if q:
        query = query.filter(AuditLog.details.ilike(f"%{q}%"))
    logs = query.limit(200).all()
    return [
        {
            "id": l.id,
            "user_id": l.user_id,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "details": l.details,
            "ip_address": l.ip_address,
            "created_at": l.created_at,
        }
        for l in logs
    ]


@router.get("/export")
def export_logs(user: User = Depends(require_roles("Admin")), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(1000).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "user_id", "action", "resource_type", "resource_id", "details", "ip", "created_at"])
    for l in logs:
        writer.writerow([l.id, l.user_id, l.action, l.resource_type, l.resource_id, l.details, l.ip_address, l.created_at])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit_logs.csv"},
    )
