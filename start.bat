@echo off
chcp 65001 > nul
cd /d "%~dp0"
call .\venv\Scripts\Activate.bat
python src\main.py
pause
