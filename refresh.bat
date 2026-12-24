@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
python refresh_auth.py
if %errorlevel% neq 0 (
    pause
    exit /b %errorlevel%
)
python run.py
pause