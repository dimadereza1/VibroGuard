@echo off
title VibroGuard IoT Launcher
echo ===================================================
echo   VibroGuard IoT - Starting Server and Desktop App
echo ===================================================

echo [1/2] Starting Django server (shared DB)...
start "VibroGuard Server" cmd /k "cd /d "%~dp0vibroguard_project" && call venv\Scripts\activate.bat && py manage.py runserver"

timeout /t 3 /nobreak >nul
start "" http://127.0.0.1:8000/

echo [2/2] Starting VibroGuard Desktop...
cd /d "%~dp0vibroguard_desktop"
call venv\Scripts\activate.bat
python main.py
pause
