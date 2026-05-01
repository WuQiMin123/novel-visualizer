@echo off
REM Start backend
cd /d D:\projects\ai\novel-visualizer\backend
start "novelvis-backend" cmd /c ".venv\Scripts\uvicorn src.api.main:app --host 0.0.0.0 --port 8006"

REM Wait
timeout /t 5 > nul

REM Start frontend
cd /d D:\projects\ai\novel-visualizer\frontend
start "novelvis-frontend" cmd /c "npx vite --host --port 5180"

echo.
echo ========================================
echo  Backend: http://localhost:8006
echo  Frontend: http://localhost:5180
echo ========================================
echo.
echo  Close both windows or run: taskkill /F /FI "WINDOWTITLE eq novelvis-*"
echo.
