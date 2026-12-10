@echo off
title SpaceGuard AI Launcher
set ROOT_DIR=%~dp0

echo Starting SpaceGuard AI Backend (http://127.0.0.1:8000)...
start "SpaceGuard AI - Backend" cmd /k "cd /d "%ROOT_DIR%backend" && .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"

echo Starting SpaceGuard AI Frontend (http://localhost:5173)...
start "SpaceGuard AI - Frontend" cmd /k "cd /d "%ROOT_DIR%frontend" && npm run dev"

echo Waiting for servers to initialize...
timeout /t 4 /nobreak >nul

echo Opening SpaceGuard AI in your browser...
start http://localhost:5173
