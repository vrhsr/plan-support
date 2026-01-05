@echo off
REM Start the Plan Prediction API

echo ========================================
echo Starting Plan Prediction API
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please make sure you're in the correct directory.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting API server...
echo The API will be available at: http://localhost:8000
echo Interactive docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn main:app --reload
