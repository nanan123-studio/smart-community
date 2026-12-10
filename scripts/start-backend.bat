@echo off
setlocal
set "PROJECT_ROOT=%~dp0.."
if not exist "%PROJECT_ROOT%\.venv\Scripts\python.exe" (
  echo Python virtual environment not found. Follow README.md first.
  pause
  exit /b 1
)
if not exist "%PROJECT_ROOT%\.env" (
  echo Project .env file not found. Follow README.md first.
  pause
  exit /b 1
)
cd /d "%PROJECT_ROOT%\backend"
"%PROJECT_ROOT%\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 (
  echo Backend could not start. Check port 8000 and database initialization.
  pause
)
