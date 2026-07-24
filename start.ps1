# AIVOA Complaint Management - Quick Start Scripts (Windows PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " AIVOA Complaint Management System" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check .env file
if (-not (Test-Path "backend\.env")) {
    Write-Host "Creating backend\.env from template..." -ForegroundColor Yellow
    Copy-Item "backend\.env.example" "backend\.env"
    Write-Host ""
    Write-Host "IMPORTANT: Edit backend\.env and add your GEMINI_API_KEY" -ForegroundColor Red
    Write-Host "Get your key from: https://aistudio.google.com/apikey" -ForegroundColor Yellow
    Write-Host ""
}

# Check if Docker is available for PostgreSQL
$dockerAvailable = $null -ne (Get-Command docker -ErrorAction SilentlyContinue)

if ($dockerAvailable) {
    Write-Host "Starting PostgreSQL with Docker..." -ForegroundColor Green
    docker compose up db -d
    Start-Sleep -Seconds 5
} else {
    Write-Host "Docker not found. Ensure PostgreSQL is running on localhost:5432" -ForegroundColor Yellow
    Write-Host "Database: complaint_qms | User: postgres | Password: postgres" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Starting Backend (port 8000)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8000"

Start-Sleep -Seconds 3

Write-Host "Starting Frontend (port 5173)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm run dev"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Application starting!" -ForegroundColor Green
Write-Host " Frontend: http://localhost:5173" -ForegroundColor White
Write-Host " Backend:  http://localhost:8000" -ForegroundColor White
Write-Host " API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
