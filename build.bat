@echo off
REM Build script for creating Windows executable

REM Optional: Install dependencies (skip if уже установлено)
pip install -r requirements.txt
pip install pyinstaller

REM Build executable with icon
pyinstaller --onefile --windowed --name="УчетЗаявок" --icon="logo.ico" main.py

echo Build complete! Check the 'dist' folder for the executable.
pause