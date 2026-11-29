@echo off
title CyberSec Platform Launcher
cd /d "%~dp0"

echo ========================================
echo  CyberSec Platform - Starting...
echo ========================================

if not exist "D:\cn-lab\cybersec" mkdir "D:\cn-lab\cybersec"
if not exist "D:\cn-lab\cybersec\uploads" mkdir "D:\cn-lab\cybersec\uploads"

cd backend
if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
python seed_data.py

echo Starting backend on http://localhost:8000 ...
start "CyberSec Backend" cmd /k "cd /d %~dp0backend && call venv\Scripts\activate.bat && uvicorn app.main:app --host 127.0.0.1 --port 8000"

cd ..\frontend
if not exist node_modules (
    echo Installing frontend packages (first time only)...
    call npm install
)

echo Starting frontend on http://localhost:5173 ...
start "CyberSec Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 8 /nobreak >nul
start http://localhost:5173

echo.
echo ========================================
echo  Open: http://localhost:5173
echo  Login: admin@cybersec.com / Admin@12345
echo ========================================
pause
