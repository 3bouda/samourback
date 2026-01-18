@echo off
echo =============================================
echo    Setting up samourback project (FastAPI + BLIP)
echo =============================================
echo.

echo 1. Checking for Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python 3.10+ from https://www.python.org
    pause
    exit /b 1
)

echo 2. Creating virtual environment...
python -m venv venv

echo 3. Activating virtual environment...
call venv\Scripts\activate.bat

echo 4. Upgrading pip...
python -m pip install --upgrade pip

echo 5. Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt

echo.
echo =============================================
echo Setup finished!
echo.
echo To start the server:
echo    1. Double-click start.bat (or run in terminal:)
echo    venv\Scripts\activate
echo    uvicorn main:app --reload
echo.
echo Press any key to close...
pause
