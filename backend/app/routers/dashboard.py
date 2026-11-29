"""Security dashboard analytics routes."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import Date, cast, func
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, require_roles
from app.database import get_db
from app.models import (
    FileVault,
    LoginLog,
    PasswordVault,
    PhishingReport,
    User,
    UserSession,
)
from app.schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def dashboard_stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_passwords = db.query(func.count(PasswordVault.id)).filter(PasswordVault.user_id == user.id).scalar() or 0
    total_files = db.query(func.count(FileVault.id)).filter(FileVault.user_id == user.id).scalar() or 0
    weak_passwords = (
        db.query(func.count(PasswordVault.id))
        .filter(PasswordVault.user_id == user.id, PasswordVault.strength_label == "Weak")
        .scalar()
        or 0
    )
    phishing_count = db.query(func.count(PhishingReport.id)).scalar() or 0
    active_sessions = db.query(func.count(UserSession.id)).filter(UserSession.is_active == True).scalar() or 0

    # Weekly activity from login logs
    weekly_activity = []
    for i in range(7):
        day = datetime.utcnow().date() - timedelta(days=6 - i)
        count = (
            db.query(func.count(LoginLog.id))
            .filter(cast(LoginLog.created_at, Date) == day)
            .scalar()
            or 0
        )
        weekly_activity.append({"day": day.strftime("%a"), "count": count})

    password_health = [
        {"label": "Strong", "count": db.query(PasswordVault).filter(PasswordVault.user_id == user.id, PasswordVault.strength_label == "Strong").count()},
        {"label": "Medium", "count": db.query(PasswordVault).filter(PasswordVault.user_id == user.id, PasswordVault.strength_label == "Medium").count()},
        {"label": "Weak", "count": weak_passwords},
    ]

    file_stats = db.query(FileVault.file_type, func.count(FileVault.id)).filter(FileVault.user_id == user.id).group_by(FileVault.file_type).all()
    file_encryption_stats = [{"type": t or "unknown", "count": c} for t, c in file_stats]

    threat_stats = db.query(PhishingReport.risk_level, func.count(PhishingReport.id)).group_by(PhishingReport.risk_level).all()
    threat_detection_stats = [{"level": l, "count": c} for l, c in threat_stats] or [
        {"level": "Safe", "count": 0},
        {"level": "Suspicious", "count": 0},
        {"level": "High Risk", "count": 0},
    ]

    return DashboardStats(
        total_users=total_users,
        total_passwords=total_passwords,
        total_encrypted_files=total_files,
        weak_passwords=weak_passwords,
        security_score=user.security_score,
        phishing_attempts=phishing_count,
        active_sessions=active_sessions,
        weekly_activity=weekly_activity,
        password_health=password_health,
        file_encryption_stats=file_encryption_stats,
        threat_detection_stats=threat_detection_stats,
    )
