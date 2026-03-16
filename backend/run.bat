@echo off
echo ========================================
echo AI Security Reviewer - Starting Server
echo ========================================
echo.

if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting FastAPI server on port 8080...
echo.
echo API Documentation: http://localhost:8080/api/docs
echo Health Check: http://localhost:8080/api/v1/health
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py
