"""File encryption vault routes."""

import base64
import os
import uuid
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.audit import log_action
from app.core.encryption import decrypt_data, encrypt_data, sha256_hex
from app.dependencies import get_current_user
from app.database import get_db
from app.models import FileHash, FileVault, User

router = APIRouter(prefix="/vault/files", tags=["File Vault"])

ALLOWED = {".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png"}
settings = get_settings()


@router.get("")
def list_files(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    files = db.query(FileVault).filter(FileVault.user_id == user.id).order_by(FileVault.created_at.desc()).all()
    return [
        {"id": f.id, "filename": f.original_filename, "type": f.file_type, "size": f.file_size, "created_at": f.created_at}
        for f in files
    ]


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED:
        raise HTTPException(status_code=400, detail=f"File type not allowed. Allowed: {ALLOWED}")

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail="File too large")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ciphertext, nonce = encrypt_data(content)
    stored_name = f"{uuid.uuid4().hex}{ext}.enc"
    path = os.path.join(settings.UPLOAD_DIR, stored_name)
    with open(path, "wb") as f:
        f.write(ciphertext)

    file_hash = sha256_hex(content)
    entry = FileVault(
        user_id=user.id,
        original_filename=file.filename or stored_name,
        stored_filename=stored_name,
        file_type=ext.lstrip("."),
        file_size=len(content),
        encryption_nonce=base64.b64encode(nonce).decode(),
        activity_log="Uploaded and encrypted",
    )
    db.add(entry)
    db.flush()
    db.add(FileHash(file_id=entry.id, sha256_hash=file_hash))
    db.commit()
    log_action(db, user.id, "UPLOAD", "file_vault", str(entry.id))
    return {"id": entry.id, "filename": entry.original_filename, "sha256": file_hash}


@router.get("/{file_id}/download")
def download_encrypted(file_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(FileVault).filter(FileVault.id == file_id, FileVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    path = os.path.join(settings.UPLOAD_DIR, entry.stored_filename)
    log_action(db, user.id, "DOWNLOAD_ENCRYPTED", "file_vault", str(file_id))
    return FileResponse(path, filename=entry.stored_filename)


@router.get("/{file_id}/decrypt")
def decrypt_file(file_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(FileVault).filter(FileVault.id == file_id, FileVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    path = os.path.join(settings.UPLOAD_DIR, entry.stored_filename)
    with open(path, "rb") as f:
        ciphertext = f.read()
    nonce = base64.b64decode(entry.encryption_nonce)
    plaintext = decrypt_data(ciphertext, nonce)

    fh = db.query(FileHash).filter(FileHash.file_id == file_id).order_by(FileHash.verified_at.desc()).first()
    integrity_ok = fh and sha256_hex(plaintext) == fh.sha256_hash

    import tempfile
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{entry.file_type}")
    tmp.write(plaintext)
    tmp.close()
    log_action(db, user.id, "DECRYPT", "file_vault", str(file_id), details=f"integrity={integrity_ok}")
    return FileResponse(tmp.name, filename=entry.original_filename, headers={"X-Integrity-Verified": str(integrity_ok)})


@router.get("/{file_id}/verify")
def verify_integrity(file_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(FileVault).filter(FileVault.id == file_id, FileVault.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    path = os.path.join(settings.UPLOAD_DIR, entry.stored_filename)
    with open(path, "rb") as f:
        ciphertext = f.read()
    nonce = base64.b64decode(entry.encryption_nonce)
    plaintext = decrypt_data(ciphertext, nonce)
    current_hash = sha256_hex(plaintext)
    fh = db.query(FileHash).filter(FileHash.file_id == file_id).order_by(FileHash.verified_at.desc()).first()
    return {"sha256": current_hash, "stored_hash": fh.sha256_hash if fh else None, "verified": fh and current_hash == fh.sha256_hash}
