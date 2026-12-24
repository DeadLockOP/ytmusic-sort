@echo off
cd /d "%~dp0"
echo Starting auth refresh...
venv\Scripts\python -u refresh_auth.py
echo.
pause