@echo off
echo ========================================
echo   Enterprise Language Brain - Starting
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    pause
    exit /b 1
)

REM Check Node
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Install from https://nodejs.org
    pause
    exit /b 1
)

echo [1/4] Installing Python dependencies...
cd backend
pip install -r requirements.txt --quiet

echo [2/4] Seeding database...
python seed.py

echo [3/4] Starting backend on http://localhost:8000 ...
start "ELB Backend" cmd /k "uvicorn app.main:app --reload --port 8000"

echo [4/4] Installing and starting frontend...
cd ..\frontend
if not exist node_modules (
    echo Installing npm packages (first time only - takes 2 min)...
    npm install
)
start "ELB Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo   App starting at http://localhost:5173
echo   API docs at   http://localhost:8000/docs
echo ========================================
echo.
echo Add your Groq API key to .env file for AI responses
echo Get free key at: https://console.groq.com
echo.
start http://localhost:5173
pause
