@echo off
chcp 65001 >nul
echo ===================================================
echo   VibroGuard IoT - Запуск Сайту + Програми на ПК
echo ===================================================

echo [1/2] Запуск фонового сервера Django (спільна БД)...
cd /d "%~dp0vibroguard_project"
if exist "venv\Scripts\activate.bat" (
    start "VibroGuard Server" cmd /k "call venv\Scripts\activate.bat && py manage.py runserver"
) else (
    start "VibroGuard Server" cmd /k "py manage.py runserver"
)

timeout /t 3 /nobreak >nul

echo [2/2] Запуск програми на комп'ютер (VibroGuard Desktop)...
cd /d "%~dp0vibroguard_desktop"
call start_desktop_windows.bat
