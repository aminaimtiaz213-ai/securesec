# Run CyberSec Platform on Another Laptop

Follow these steps on any Windows, Mac, or Linux machine.

---

## What you need installed first

| Software | Version | Download |
|----------|---------|----------|
| **Python** | 3.10 or newer | https://www.python.org/downloads/ |
| **Node.js** | 18 or newer (includes npm) | https://nodejs.org/ |

During Python install on Windows, check **“Add Python to PATH”**.

---

## Step 1 — Unzip the project

1. Copy `cybersec-platform.zip` to the other laptop.
2. Extract to a folder, for example:
   - Windows: `C:\Projects\cybersec-platform`
   - Mac/Linux: `~/cybersec-platform`

You should see folders: `backend`, `frontend`, `database`, `start-project.bat`.

---

## Step 2 — Backend setup (one time)

Open **Terminal** / **PowerShell** / **Command Prompt**:

### Windows
```powershell
cd C:\Projects\cybersec-platform\backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed_data.py
```

### Mac / Linux
```bash
cd ~/cybersec-platform/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed_data.py
```

**Edit `.env` if needed** — default uses SQLite (no Oracle required):

```
DATABASE_URL=sqlite:///./cybersec.db
```

For Oracle on another machine, change `DATABASE_URL` to your Oracle connection string and run `database/oracle_schema.sql` first.

After `seed_data.py` you should see:
```
admin@cybersec.com / Admin@12345
analyst@cybersec.com / Analyst@12345
```

---

## Step 3 — Frontend setup (one time)

Open a **new** terminal:

```bash
cd path/to/cybersec-platform/frontend
npm install
```

---

## Step 4 — Run the project

### Easy way (Windows only)

Double-click **`start-project.bat`** in the project folder.

### Manual way (Windows / Mac / Linux)

**Terminal 1 — Backend:**
```bash
cd backend
# activate venv (see Step 2)
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

---

## Step 5 — Open in browser

| URL | Purpose |
|-----|---------|
| **http://localhost:5173** | Main app |
| **http://localhost:8000/docs** | API documentation |

### Login
| Email | Password |
|-------|----------|
| `admin@cybersec.com` | `Admin@12345` |

---

## Troubleshooting on another laptop

| Problem | Solution |
|---------|----------|
| `python` not found | Install Python; use `python3` on Mac/Linux |
| `npm` not found | Install Node.js from nodejs.org |
| Port 5173 in use | Close other apps or run `npm run dev -- --port 5174` |
| Port 8000 in use | Run `uvicorn app.main:app --port 8001` and update `frontend/vite.config.js` proxy |
| Login fails | Run `python seed_data.py` again in `backend` |
| Blank page | Wait 10 sec; check both terminals are running |
| CORS error | Ensure frontend uses port 5173 and backend is on 8000 |

---

## Project structure (quick reference)

```
cybersec-platform/
├── backend/           # FastAPI API
│   ├── app/           # Python code
│   ├── seed_data.py   # Create DB + demo users
│   ├── requirements.txt
│   └── .env           # Config (create from .env.example)
├── frontend/          # React UI
│   ├── src/
│   └── package.json
├── database/          # Oracle SQL schema (optional)
├── start-project.bat  # Windows launcher
└── START-HERE.md
```

---

## For university demo / presentation

1. Start project before class (`start-project.bat`)
2. Login as `admin@cybersec.com`
3. Show: Dashboard → Password Vault → Phishing Scan → Incidents
4. Keep both terminal windows open during demo

---

## Optional: use Oracle instead of SQLite

1. Install Oracle XE or connect to university Oracle server
2. Run `database/oracle_schema.sql`
3. Edit `backend/.env`:
   ```
   DATABASE_URL=oracle+oracledb://user:pass@host:1521/?service_name=XEPDB1
   ```
4. Run `python seed_data.py`

SQLite is recommended for quick demos on any laptop without Oracle.
