@echo off
echo ========================================
echo  AIVOA Complaint Management System
echo ========================================
echo.

if not exist backend\.env (
    echo Creating backend\.env from template...
    copy backend\.env.example backend\.env
    echo.
    echo IMPORTANT: Edit backend\.env and add your GEMINI_API_KEY
    echo Get your key from: https://aistudio.google.com/apikey
    echo.
)

echo Starting PostgreSQL with Docker...
docker compose up db -d
timeout /t 5 /nobreak > nul

echo Starting Backend on port 8000...
start "AIVOA Backend" cmd /k "cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"

timeout /t 3 /nobreak > nul

echo Starting Frontend on port 5173...
start "AIVOA Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo  Application starting!
echo  Frontend: http://localhost:5173
echo  Backend:  http://localhost:8000
echo  API Docs: http://localhost:8000/docs
echo ========================================
