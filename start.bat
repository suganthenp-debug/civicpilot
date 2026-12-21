@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Install Python 3.10-3.12 from python.org and tick "Add to PATH". & pause & exit /b 1)
where npm >nul 2>nul || (echo Install Node.js 20 LTS from nodejs.org. & pause & exit /b 1)
if not exist backend\.venv python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -q -r backend\requirements.txt || (pause & exit /b 1)
if not exist frontend\node_modules (pushd frontend & call npm install & popd)
start "CivicPilot API" /d backend cmd /k .venv\Scripts\python -m uvicorn main:app --port 8000
start "CivicPilot Web" /d frontend cmd /k npm run dev
timeout /t 6 >nul
start http://localhost:5173
