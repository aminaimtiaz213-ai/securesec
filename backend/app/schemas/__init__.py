"""Pydantic request/response schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    mfa_token: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    mfa_required: bool = False


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


class MFASetupResponse(BaseModel):
    secret: str
    provisioning_uri: str


class MFAVerify(BaseModel):
    token: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    roles: List[str] = []
    mfa_enabled: bool
    security_score: int

    class Config:
        from_attributes = True


class PasswordCreate(BaseModel):
    title: str
    username: Optional[str] = None
    password: str
    url: Optional[str] = None
    category: Optional[str] = "General"
    expires_at: Optional[datetime] = None
    notes: Optional[str] = None


class PasswordUpdate(BaseModel):
    title: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    url: Optional[str] = None
    category: Optional[str] = None
    expires_at: Optional[datetime] = None
    notes: Optional[str] = None


class PasswordResponse(BaseModel):
    id: int
    title: str
    username: Optional[str]
    url: Optional[str]
    category: Optional[str]
    strength_score: int
    strength_label: Optional[str]
    expires_at: Optional[datetime]
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class PasswordReveal(BaseModel):
    password: str


class PasswordGenerateRequest(BaseModel):
    length: int = Field(default=16, ge=8, le=64)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    history_id: int


class PhishingAnalyzeRequest(BaseModel):
    input_type: str = Field(pattern="^(url|email)$")
    content: str


class PhishingResponse(BaseModel):
    id: int
    risk_score: int
    risk_level: str
    findings: List[str]

    class Config:
        from_attributes = True


class IncidentCreate(BaseModel):
    title: str
    description: str
    severity: str = Field(pattern="^(Low|Medium|High|Critical)$")


class IncidentUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[int] = None
    resolution_notes: Optional[str] = None


class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    severity: str
    status: str
    reported_by: int
    assigned_to: Optional[int]
    resolution_notes: Optional[str]
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True


class QuizSubmit(BaseModel):
    answers: dict


class QuizResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    module_type: str
    questions: list

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_users: int
    total_passwords: int
    total_encrypted_files: int
    weak_passwords: int
    security_score: int
    phishing_attempts: int
    active_sessions: int
    weekly_activity: List[dict]
    password_health: List[dict]
    file_encryption_stats: List[dict]
    threat_detection_stats: List[dict]
