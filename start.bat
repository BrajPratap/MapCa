@echo off
REM ===========================================================================
REM  MapCa AI - one-click dev server
REM  Double-click this file to start the site, then it opens your browser.
REM ===========================================================================
cd /d "%~dp0"

set PORT=8000
set RELOAD=0

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Python venv not found at .venv\Scripts\python.exe
  echo Create it first:  python -m venv .venv
  echo Then install:     .venv\Scripts\python.exe -m pip install -r backend\requirements.txt
  pause
  exit /b 1
)

echo Starting MapCa AI on http://127.0.0.1:%PORT% ...
echo (Close the new "MapCa Server" window to stop it.)
start "MapCa Server" cmd /k ".venv\Scripts\python.exe backend\run.py"

REM Wait for the server to boot, then open the browser.
timeout /t 6 /nobreak >nul
start "" "http://127.0.0.1:%PORT%/"
exit /b 0
