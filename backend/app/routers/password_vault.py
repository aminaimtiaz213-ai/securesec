"""Password vault routes."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.audit import log_action
from app.core.encryption import analyze_password_strength, encrypt_text, decrypt_text, generate_secure_password
from app.dependencies import get_client_ip, get_current_user
from app.database import get_db
from app.models import PasswordHistory, PasswordVault, User
from app.schemas import (
    PasswordCreate,
    PasswordGenerateRequest,
    PasswordResponse,
    PasswordReveal,
    PasswordUpdate,
)

router = APIRouter(prefix="/vault/passwords", tags=["Password Vault"])


@router.get("", response_model=List[PasswordResponse])
def list_passwords(
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(PasswordVault).filter(PasswordVault.user_id == user.id)
    if category:
        query = query.filter(PasswordVault.category == category)
    if q:
        query = query.filter(PasswordVault.title.ilike(f"%{q}%"))
    return query.order_by(PasswordVault.updated_at.desc()).all()


@router.post("", response_model=PasswordResponse, status_code=201)
def create_password(data: PasswordCreate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    strength = analyze_password_strength(data.password)
    entry = PasswordVault(
        user_id=user.id,
        title=data.title,
        username=data.username,
        encrypted_password=encrypt_text(data.password),
        url=data.url,
        category=data.category,
        strength_score=strength["score"],
        strength_label=strength["label"],
        expires_at=data.expires_at,
        notes=data.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    log_action(db, user.id, "CREATE", "password_vault", str(entry.id), ip_address=get_client_ip(request))
    return entry


@router.get("/{vault_id}", response_model=PasswordResponse)
def get_password(vault_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(PasswordVault).filter(PasswordVault.id == vault_id, PasswordVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    return entry


@router.get("/{vault_id}/reveal", response_model=PasswordReveal)
def reveal_password(vault_id: int, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(PasswordVault).filter(PasswordVault.id == vault_id, PasswordVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    log_action(db, user.id, "REVEAL", "password_vault", str(vault_id), ip_address=get_client_ip(request))
    return PasswordReveal(password=decrypt_text(entry.encrypted_password))


@router.put("/{vault_id}", response_model=PasswordResponse)
def update_password(vault_id: int, data: PasswordUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(PasswordVault).filter(PasswordVault.id == vault_id, PasswordVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    if data.password:
        db.add(PasswordHistory(vault_id=entry.id, encrypted_password=entry.encrypted_password))
        strength = analyze_password_strength(data.password)
        entry.encrypted_password = encrypt_text(data.password)
        entry.strength_score = strength["score"]
        entry.strength_label = strength["label"]
    for field in ["title", "username", "url", "category", "expires_at", "notes"]:
        val = getattr(data, field)
        if val is not None:
            setattr(entry, field, val)
    db.commit()
    db.refresh(entry)
    log_action(db, user.id, "UPDATE", "password_vault", str(vault_id))
    return entry


@router.delete("/{vault_id}")
def delete_password(vault_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(PasswordVault).filter(PasswordVault.id == vault_id, PasswordVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(entry)
    db.commit()
    log_action(db, user.id, "DELETE", "password_vault", str(vault_id))
    return {"message": "Deleted"}


@router.post("/generate")
def generate_password(data: PasswordGenerateRequest):
    pwd = generate_secure_password(data.length)
    strength = analyze_password_strength(pwd)
    return {"password": pwd, **strength}


@router.get("/{vault_id}/history")
def password_history(vault_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(PasswordVault).filter(PasswordVault.id == vault_id, PasswordVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    history = db.query(PasswordHistory).filter(PasswordHistory.vault_id == vault_id).order_by(PasswordHistory.changed_at.desc()).all()
    return [{"id": h.id, "changed_at": h.changed_at} for h in history]


@router.get("/meta/expiring")
def expiring_passwords(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import datetime, timedelta
    soon = datetime.utcnow() + timedelta(days=30)
    items = (
        db.query(PasswordVault)
        .filter(PasswordVault.user_id == user.id, PasswordVault.expires_at != None, PasswordVault.expires_at <= soon)
        .all()
    )
    return [{"id": i.id, "title": i.title, "expires_at": i.expires_at} for i in items]
