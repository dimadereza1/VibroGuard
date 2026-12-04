#!/usr/bin/env bash
set -e

echo "==================================================="
echo "  VibroGuard Desktop - Запуск програми на ПК"
echo "==================================================="

if [ ! -d "venv" ]; then
    echo "[1/3] Створення віртуального середовища..."
    python3 -m venv venv
fi

echo "[2/3] Встановлення залежностей..."
source venv/bin/activate
pip install -r requirements.txt

echo "[3/3] Запуск десктопного додатку VibroGuard..."
python main.py
