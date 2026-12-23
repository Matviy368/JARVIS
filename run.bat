@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -m pip install -r requirements.txt && py main.py) else (echo Python 3.11+ not found. Install from https://www.python.org/downloads/windows/ and enable Add Python to PATH.)
pause
