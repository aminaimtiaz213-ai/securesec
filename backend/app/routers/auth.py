"""Authentication routes: register, login, JWT, MFA, password reset, sessions."""

import json
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.audit import log_action
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_mfa_secret,
    generate_password_reset_token,
    get_mfa_provisioning_uri,
    hash_password,
    verify_mfa_token,
    verify_password,
    verify_password_reset_token,
)
from app.dependencies import get_client_ip, get_current_user, get_user_roles, new_session_jti
from app.database import get_db
from app.models import LoginLog, Role, User, UserRole, UserSession
from app.schemas import (
    MFASetupResponse,
    MFAVerify,
    PasswordResetConfirm,
    PasswordResetRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.analytics import analyze_login_risk

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _user_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        roles=get_user_roles(user),
        mfa_enabled=user.mfa_enabled,
        security_score=user.security_score,
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister, request: Request, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == data.email) | (User.username == data.username)).first():
        raise HTTPException(status_code=400, detail="Email or username already exists")
    user = User(
        email=data.email,
        username=data.username,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    db.flush()
    user_role = db.query(Role).filter(Role.name == "User").first()
    if user_role:
        db.add(UserRole(user_id=user.id, role_id=user_role.id))
    db.commit()
    db.refresh(user)
    log_action(db, user.id, "REGISTER", "user", str(user.id), ip_address=get_client_ip(request))
    return _user_response(user)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, request: Request, db: Session = Depends(get_db)):
    ip = get_client_ip(request)
    user = db.query(User).filter(User.email == data.email).first()
    risk_score, flags = analyze_login_risk(db, user.id if user else None, data.email, ip)

    if not user or not verify_password(data.password, user.password_hash):
        db.add(LoginLog(email=data.email, success=0, ip_address=ip, risk_score=risk_score, risk_flags=",".join(flags)))
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if user.mfa_enabled:
        if not data.mfa_token or not verify_mfa_token(user.mfa_secret, data.mfa_token):
            return TokenResponse(access_token="", refresh_token="", mfa_required=True)

    jti = new_session_jti()
    access = create_access_token({"sub": str(user.id), "jti": jti})
    refresh = create_refresh_token({"sub": str(user.id), "jti": jti})
    session = UserSession(
        user_id=user.id,
        token_jti=jti,
        ip_address=ip,
        user_agent=request.headers.get("user-agent"),
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )
    db.add(session)
    db.add(LoginLog(user_id=user.id, email=data.email, success=1, ip_address=ip, risk_score=risk_score))
    db.commit()
    log_action(db, user.id, "LOGIN", "session", jti, ip_address=ip)
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return _user_response(user)


@router.post("/password-reset/request")
def password_reset_request(data: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if user:
        token = generate_password_reset_token(user.email)
        user.reset_token = token
        db.commit()
        return {"message": "If email exists, reset token generated", "reset_token": token}
    return {"message": "If email exists, reset instructions sent"}


@router.post("/password-reset/confirm")
def password_reset_confirm(data: PasswordResetConfirm, db: Session = Depends(get_db)):
    email = verify_password_reset_token(data.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password_hash = hash_password(data.new_password)
    user.reset_token = None
    db.commit()
    return {"message": "Password updated successfully"}


@router.post("/mfa/setup", response_model=MFASetupResponse)
def mfa_setup(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    secret = generate_mfa_secret()
    user.mfa_secret = secret
    db.commit()
    return MFASetupResponse(secret=secret, provisioning_uri=get_mfa_provisioning_uri(secret, user.email))


@router.post("/mfa/enable")
def mfa_enable(data: MFAVerify, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not user.mfa_secret or not verify_mfa_token(user.mfa_secret, data.token):
        raise HTTPException(status_code=400, detail="Invalid MFA token")
    user.mfa_enabled = True
    db.commit()
    return {"message": "MFA enabled"}


@router.post("/mfa/disable")
def mfa_disable(data: MFAVerify, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_mfa_token(user.mfa_secret or "", data.token):
        raise HTTPException(status_code=400, detail="Invalid MFA token")
    user.mfa_enabled = False
    user.mfa_secret = None
    db.commit()
    return {"message": "MFA disabled"}


@router.get("/sessions")
def list_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(UserSession).filter(UserSession.user_id == user.id, UserSession.is_active == True).all()
    return [
        {"id": s.id, "ip": s.ip_address, "created_at": s.created_at, "expires_at": s.expires_at}
        for s in sessions
    ]


@router.delete("/sessions/{session_id}")
def revoke_session(session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(UserSession).filter(UserSession.id == session_id, UserSession.user_id == user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    s.is_active = False
    db.commit()
    return {"message": "Session revoked"}


@router.post("/logout")
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(UserSession).filter(UserSession.user_id == user.id).update({"is_active": False})
    db.commit()
    log_action(db, user.id, "LOGOUT", "session")
    return {"message": "Logged out"}
