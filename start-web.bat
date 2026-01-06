@echo off
REM Quick start script for web interface (Windows)

echo Starting Appian Assistant Web Interface
echo ==========================================
echo.

REM Check if .env exists
if not exist .env (
    echo WARNING: No .env file found. Creating from template...
    copy .env.example .env
    echo Created .env - Please add your API keys before continuing
    exit /b 1
)

REM Start backend in new window
echo Starting backend server...
start "Appian Assistant Backend" cmd /k ".venv\Scripts\activate.bat && uvicorn appian_assistant.api.main:app --reload --port 8000"

REM Wait a bit
timeout /t 3 /nobreak > nul

REM Start frontend in new window
echo Starting frontend server...
start "Appian Assistant Frontend" cmd /k "cd frontend && npm start"

echo.
echo Services started!
echo    Backend:  http://localhost:8000
echo    Frontend: http://localhost:3000
echo    API Docs: http://localhost:8000/docs
echo.
echo Close the command windows to stop the services
