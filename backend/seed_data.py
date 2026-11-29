"""Seed roles, admin user, and sample quiz data."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Quiz, Role, User, UserRole

SAMPLE_QUIZ = {
    "title": "Phishing Awareness Quiz",
    "description": "Test your ability to spot phishing attempts.",
    "module_type": "phishing",
    "questions": [
        {
            "id": 1,
            "question": "A bank email asks you to click a link urgently. What do you do?",
            "options": ["Click immediately", "Verify via official website", "Reply with password", "Forward to friends"],
            "correct": "Verify via official website",
        },
        {
            "id": 2,
            "question": "Which is the strongest password?",
            "options": ["password123", "P@ssw0rd!", "K9#mT2$xLq8!vR", "admin"],
            "correct": "K9#mT2$xLq8!vR",
        },
        {
            "id": 3,
            "question": "What does MFA add?",
            "options": ["Faster login", "Second verification factor", "More ads", "Bigger fonts"],
            "correct": "Second verification factor",
        },
    ],
}


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for name, desc in [
            ("Admin", "Full system access"),
            ("Security Analyst", "Security operations access"),
            ("User", "Standard user access"),
        ]:
            if not db.query(Role).filter(Role.name == name).first():
                db.add(Role(name=name, description=desc))
        db.commit()

        if not db.query(User).filter(User.email == "admin@cybersec.com").first():
            admin = User(
                email="admin@cybersec.com",
                username="admin",
                password_hash=hash_password("Admin@12345"),
                full_name="System Administrator",
                security_score=85,
                mfa_enabled=False,
            )
            db.add(admin)
            db.flush()
            admin_role = db.query(Role).filter(Role.name == "Admin").first()
            analyst_role = db.query(Role).filter(Role.name == "Security Analyst").first()
            db.add(UserRole(user_id=admin.id, role_id=admin_role.id))

            analyst = User(
                email="analyst@cybersec.com",
                username="analyst",
                password_hash=hash_password("Analyst@12345"),
                full_name="Security Analyst",
                security_score=75,
            )
            db.add(analyst)
            db.flush()
            db.add(UserRole(user_id=analyst.id, role_id=analyst_role.id))

        if not db.query(Quiz).first():
            db.add(
                Quiz(
                    title=SAMPLE_QUIZ["title"],
                    description=SAMPLE_QUIZ["description"],
                    module_type=SAMPLE_QUIZ["module_type"],
                    questions_json=json.dumps(SAMPLE_QUIZ["questions"]),
                    is_active=1,
                )
            )
        db.commit()
        print("Seed complete.")
        print("  admin@cybersec.com / Admin@12345")
        print("  analyst@cybersec.com / Analyst@12345")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
