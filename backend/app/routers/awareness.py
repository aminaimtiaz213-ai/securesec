"""Security awareness quizzes routes."""

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.database import get_db
from app.models import Quiz, QuizResult, User

router = APIRouter(prefix="/awareness", tags=["Security Awareness"])

SECURITY_TIPS = [
    "Use unique passwords for every account.",
    "Enable MFA on email and banking.",
    "Think before clicking links in emails.",
    "Keep software and OS patched.",
    "Encrypt sensitive files at rest.",
    "Report phishing to your security team.",
]


@router.get("/tips")
def get_tips():
    return {"tips": SECURITY_TIPS}


@router.get("/quizzes", response_model=List[dict])
def list_quizzes(db: Session = Depends(get_db)):
    quizzes = db.query(Quiz).filter(Quiz.is_active == 1).all()
    return [
        {"id": q.id, "title": q.title, "description": q.description, "module_type": q.module_type}
        for q in quizzes
    ]


@router.get("/quizzes/{quiz_id}")
def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    q = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Quiz not found")
    questions = json.loads(q.questions_json)
    for question in questions:
        question.pop("correct", None)
    return {"id": q.id, "title": q.title, "description": q.description, "questions": questions}


@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz(quiz_id: int, payload: dict, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    answers = payload.get("answers", payload)
    q = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Quiz not found")
    questions = json.loads(q.questions_json)
    score = 0
    for question in questions:
        qid = str(question["id"])
        if answers.get(qid) == question.get("correct"):
            score += 1
    result = QuizResult(
        quiz_id=quiz_id,
        user_id=user.id,
        score=score,
        total_questions=len(questions),
        answers_json=json.dumps(answers),
    )
    db.add(result)
    db.commit()
    return {"score": score, "total": len(questions), "percentage": round(100 * score / len(questions), 1)}


@router.get("/progress")
def my_progress(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    results = db.query(QuizResult).filter(QuizResult.user_id == user.id).order_by(QuizResult.completed_at.desc()).all()
    return [
        {"quiz_id": r.quiz_id, "score": r.score, "total": r.total_questions, "completed_at": r.completed_at}
        for r in results
    ]
