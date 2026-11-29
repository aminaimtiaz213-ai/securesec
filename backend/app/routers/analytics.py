"""User behavior analytics routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, require_roles
from app.database import get_db
from app.models import LoginLog, User

router = APIRouter(prefix="/analytics", tags=["User Behavior Analytics"])


@router.get("/login-logs")
def login_logs(user: User = Depends(require_roles("Admin", "Security Analyst")), db: Session = Depends(get_db)):
    logs = db.query(LoginLog).order_by(LoginLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": l.id,
            "email": l.email,
            "success": bool(l.success),
            "ip_address": l.ip_address,
            "risk_score": l.risk_score,
            "risk_flags": l.risk_flags,
            "created_at": l.created_at,
        }
        for l in logs
    ]


@router.get("/my-activity")
def my_activity(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    logs = db.query(LoginLog).filter(LoginLog.user_id == user.id).order_by(LoginLog.created_at.desc()).limit(20).all()
    return [{"success": bool(l.success), "ip": l.ip_address, "risk_score": l.risk_score, "at": l.created_at} for l in logs]
