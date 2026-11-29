"""Phishing detection routes."""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.database import get_db
from app.models import PhishingReport, User
from app.schemas import PhishingAnalyzeRequest, PhishingResponse
from app.services.phishing import analyze_phishing

router = APIRouter(prefix="/phishing", tags=["Phishing Detection"])


@router.post("/analyze", response_model=PhishingResponse)
def analyze(data: PhishingAnalyzeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    score, level, findings = analyze_phishing(data.input_type, data.content)
    report = PhishingReport(
        user_id=user.id,
        input_type=data.input_type,
        content=data.content[:2000],
        risk_score=score,
        risk_level=level,
        findings="; ".join(findings),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return PhishingResponse(id=report.id, risk_score=score, risk_level=level, findings=findings)


@router.get("/reports")
def list_reports(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reports = db.query(PhishingReport).filter(PhishingReport.user_id == user.id).order_by(PhishingReport.created_at.desc()).limit(50).all()
    return [
        {"id": r.id, "input_type": r.input_type, "risk_score": r.risk_score, "risk_level": r.risk_level, "created_at": r.created_at}
        for r in reports
    ]
