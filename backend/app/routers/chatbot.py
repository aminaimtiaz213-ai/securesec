"""AI security chatbot routes."""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.database import get_db
from app.models import ChatHistory, User
from app.schemas import ChatRequest, ChatResponse
from app.services.chatbot import get_chatbot_reply

router = APIRouter(prefix="/chat", tags=["Security Chatbot"])


@router.post("", response_model=ChatResponse)
def chat(data: ChatRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(ChatHistory(user_id=user.id, role="user", message=data.message))
    reply = get_chatbot_reply(data.message)
    assistant = ChatHistory(user_id=user.id, role="assistant", message=reply)
    db.add(assistant)
    db.commit()
    db.refresh(assistant)
    return ChatResponse(reply=reply, history_id=assistant.id)


@router.get("/history")
def get_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == user.id)
        .order_by(ChatHistory.created_at.desc())
        .limit(50)
        .all()
    )
    return [{"id": r.id, "role": r.role, "message": r.message, "created_at": r.created_at} for r in reversed(rows)]
