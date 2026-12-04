@echo off
chcp 65001 >nul
echo ===================================================
echo   VibroGuard Desktop - Запуск програми на ПК
echo ===================================================

if not exist "venv" (
    echo [1/3] Створення віртуального середовища...
    py -m venv venv
)

echo [2/3] Встановлення залежностей (CustomTkinter, Matplotlib, Requests)...
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo [3/3] Запуск десктопного додатку VibroGuard...
start "" pythonw main.py
exit
