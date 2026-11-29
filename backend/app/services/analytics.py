"""User behavior analytics service."""

from datetime import datetime, time
from typing import List, Tuple

from sqlalchemy.orm import Session

from app.models import LoginLog


def analyze_login_risk(
    db: Session,
    user_id: int | None,
    email: str,
    ip_address: str,
) -> Tuple[int, List[str]]:
    """
    Compute risk score for a login attempt.
    Checks failed history and unusual login hours.
    """
    score = 0
    flags: List[str] = []

    recent_fails = (
        db.query(LoginLog)
        .filter(LoginLog.email == email, LoginLog.success == 0)
        .order_by(LoginLog.created_at.desc())
        .limit(5)
        .all()
    )
    if len(recent_fails) >= 3:
        score += 40
        flags.append("Multiple recent failed logins")

    hour = datetime.now().hour
    if hour < 6 or hour > 23:
        score += 20
        flags.append("Unusual login time")

    if user_id:
        last_success = (
            db.query(LoginLog)
            .filter(LoginLog.user_id == user_id, LoginLog.success == 1)
            .order_by(LoginLog.created_at.desc())
            .first()
        )
        if last_success and last_success.ip_address and last_success.ip_address != ip_address:
            score += 25
            flags.append("New IP address")

    return min(score, 100), flags
