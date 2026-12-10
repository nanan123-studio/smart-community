@echo off
setlocal
set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%"
if not exist "node_modules\vite" (
  echo Project dependencies not found. Run npm.cmd install in the project root.
  pause
  exit /b 1
)
call npm.cmd run dev --workspace resident-preview
if errorlevel 1 (
  echo Resident preview could not start. Check whether port 5173 is occupied.
  pause
)
