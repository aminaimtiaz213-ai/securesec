# How to Run (Windows — easiest way)

## Option A — Double-click (after first setup)

1. Run **`start-project.bat`** once (installs + starts everything)
2. Open: **http://localhost:5173**
3. Login: `admin@cybersec.com` / `Admin@12345`

## Option B — Manual steps

### Terminal 1 — Backend
```powershell
cd "c:\Users\DELL\cn final sem project\cybersec-platform\backend"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Terminal 2 — Frontend
```powershell
cd "c:\Users\DELL\cn final sem project\cybersec-platform\frontend"
npm install
npm run dev
```

### Open browser
**http://localhost:5173**

| Account | Password |
|---------|----------|
| admin@cybersec.com | Admin@12345 |
| analyst@cybersec.local | Analyst@12345 |

API docs: http://localhost:8000/docs

---

**Note:** Uses **SQLite** on `D:\cn-lab\cybersec\` for local demo (no Oracle install needed).
For Oracle in production, edit `backend\.env` with your Oracle connection string.
