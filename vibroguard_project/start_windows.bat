@echo off
chcp 65001 >nul
echo ===================================================
echo   VibroGuard IoT - Запуск сервера та сайту
echo ===================================================

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo Запуск Django сервера на http://127.0.0.1:8000/ ...
start "" http://127.0.0.1:8000/
py manage.py runserver
pause
