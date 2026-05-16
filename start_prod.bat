@echo off
chcp 65001 >nul
title BQMS Production Server

echo ============================================================
echo  BQMS Battery Quality Management System - Production Mode
echo ============================================================
echo.

:: Build frontend if dist is missing or outdated
if not exist "frontend\dist\index.html" (
    echo [1/2] Building frontend...
    cd frontend
    call npm install
    call npm run build
    cd ..
    echo Frontend build complete.
    echo.
)

echo [2/2] Starting backend server...
echo.
echo Access URL: http://localhost:8000
echo Press Ctrl+C to stop.
echo.

cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
