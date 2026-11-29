# CyberSec Management Platform

Full-stack **cybersecurity management platform** for university / enterprise demonstration.

| Layer | Stack |
|-------|--------|
| Backend | Python **FastAPI**, **SQLAlchemy**, **JWT**, **Oracle DB** |
| Frontend | **React**, **TailwindCSS**, **Chart.js**, glassmorphism UI |
| Security | AES-256-GCM, bcrypt, TOTP MFA, SHA-256 file integrity |

---

## Project structure

```
cybersec-platform/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── core/                # security, encryption, audit
│   │   ├── models/              # SQLAlchemy ORM (all 13 tables)
│   │   ├── schemas/             # Pydantic DTOs
│   │   ├── routers/             # 10 module API routes
│   │   └── services/            # chatbot, phishing, analytics
│   ├── seed_data.py             # Sample users + quiz
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/               # Dashboard + 9 modules
│   │   ├── components/          # Sidebar, GlassCard
│   │   ├── api.js               # Axios API client
│   │   └── context/AuthContext.jsx
│   └── package.json
├── database/
│   └── oracle_schema.sql        # Oracle DDL
└── README.md
```

---

## Modules implemented

| # | Module | API Prefix | Features |
|---|--------|------------|----------|
| 1 | Authentication | `/api/auth` | Register, login, JWT, MFA, password reset, sessions |
| 2 | Password Vault | `/api/vault/passwords` | AES-256 storage, generator, strength, history, search |
| 3 | File Vault | `/api/vault/files` | Upload, encrypt, decrypt, SHA-256 verify |
| 4 | AI Chatbot | `/api/chat` | Security Q&A, chat history |
| 5 | Phishing Detection | `/api/phishing` | URL/email analysis, risk score |
| 6 | Dashboard | `/api/dashboard` | Stats + chart data |
| 7 | User Analytics | `/api/analytics` | Login logs, risk scoring |
| 8 | Incidents | `/api/incidents` | CRUD, severity, status |
| 9 | Audit Logs | `/api/audit` | Search, CSV export |
| 10 | Awareness | `/api/awareness` | Tips, quizzes, progress |

---

## Oracle database setup

### 1. Create user (SQL*Plus as SYSDBA)

```sql
CREATE USER cybersec IDENTIFIED BY CyberSec123;
GRANT CONNECT, RESOURCE TO cybersec;
GRANT UNLIMITED TABLESPACE TO cybersec;
```

### 2. Run schema

```bash
sqlplus cybersec/CyberSec123@localhost:1521/XEPDB1 @database/oracle_schema.sql
```

### 3. Configure backend

```bash
cd backend
cp .env.example .env
# Edit DATABASE_URL if needed
```

---

## Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: **http://localhost:8000/docs**

### Sample accounts (after seed)

| Email | Password | Role |
|-------|----------|------|
| admin@cybersec.local | Admin@12345 | Admin |
| analyst@cybersec.local | Analyst@12345 | Security Analyst |

---

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open: **http://localhost:5173**

---

## UI theme

- Primary: `#D8B4FE`
- Secondary: `#F5D0FE`
- Accent: `#C4B5FD`
- Background: `linear-gradient(135deg, #D8B4FE, #F9A8D4)`
- Glass cards: `rgba(255,255,255,0.25)` + `backdrop-filter: blur(15px)`

---

## Detection rules

**Phishing**
- Safe / Suspicious / High Risk based on keyword + URL heuristics

**Port scan / flood** (IDS project separate in `/ids`)

**Login risk**
- Failed attempts, unusual hours, new IP

---

## API authentication

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@cybersec.local","password":"Admin@12345"}'
```

Use `Authorization: Bearer <access_token>` for protected routes.

---

## Roles

| Role | Access |
|------|--------|
| Admin | Full access + audit export |
| Security Analyst | Incidents, audit, analytics |
| User | Vault, chat, phishing, awareness |

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Oracle connection failed | Check service name, listener, credentials |
| CORS error | Add frontend URL to `CORS_ORIGINS` in `.env` |
| 401 on API | Login again; token expired |
| File upload fails | Check `uploads/` folder permissions |

---

## Academic use

Built for **Computer Networks / Cybersecurity** coursework. Deploy only in controlled lab environments.
