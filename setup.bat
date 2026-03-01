@echo off
REM Setup script for RBAC Organization Management System (Windows)

echo ========================================
echo RBAC Organization Management System
echo Setup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/7] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)
echo Done.
echo.

echo [2/7] Activating virtual environment...
call venv\Scripts\activate.bat
echo Done.
echo.

echo [3/7] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo Done.
echo.

echo [4/7] Creating .env file from template...
if not exist .env (
    copy .env.example .env
    echo Created .env file. Please edit it with your database credentials.
) else (
    echo .env file already exists, skipping...
)
echo Done.
echo.

echo [5/7] Creating migrations...
python manage.py makemigrations
if errorlevel 1 (
    echo Error: Failed to create migrations
    pause
    exit /b 1
)
echo Done.
echo.

echo [6/7] Running migrations...
python manage.py migrate
if errorlevel 1 (
    echo Error: Failed to run migrations
    echo Make sure MySQL is running and .env is configured correctly
    pause
    exit /b 1
)
echo Done.
echo.

echo [7/7] Seeding database with sample data...
python manage.py seed_data
if errorlevel 1 (
    echo Warning: Failed to seed data
    echo You can run 'python manage.py seed_data' manually later
)
echo Done.
echo.

echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the development server:
echo   python manage.py runserver
echo.
echo To access the admin interface:
echo   URL: http://127.0.0.1:8000/admin/
echo   Username: admin
echo   Password: password123
echo.
echo To run example usage:
echo   python example_usage.py
echo.
pause
