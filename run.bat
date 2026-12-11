@echo off
echo ======================================================================
echo Starting AI Artisan Market Linkage ^& Smart Cataloging Platform...
echo Interactive Web Application: http://127.0.0.1:8000/
echo Interactive API Swagger Docs: http://127.0.0.1:8000/docs
echo ======================================================================

set PYTHON_CMD=python
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
)

"%PYTHON_CMD%" -m uvicorn app.main:app --reload --port 8000
if %ERRORLEVEL% neq 0 (
    echo.
    echo ERROR: Failed to start uvicorn server.
    pause
)
