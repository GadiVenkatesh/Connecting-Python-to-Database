@echo off
REM TiDB Cloud Setup Script for Windows

echo ============================================
echo RBAC System - TiDB Cloud Setup
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo [Step 1/8] Checking environment configuration...
if not exist .env (
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo [ACTION REQUIRED] Please edit .env file with your TiDB Cloud credentials:
    echo   DB_NAME=test
    echo   DB_USER=your_cluster_id.root
    echo   DB_PASSWORD=your_password
    echo   DB_HOST=gateway01.xxxxx.prod.aws.tidbcloud.com
    echo   DB_PORT=4000
    echo   DB_SSL_CA=ca.pem
    echo.
    echo After editing .env, press any key to continue...
    pause >nul
)

echo [Step 2/8] Creating virtual environment...
if not exist venv (
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Done.
) else (
    echo Virtual environment already exists, skipping...
)
echo.

echo [Step 3/8] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [Step 4/8] Installing dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo Done.
echo.

echo [Step 5/8] Testing TiDB Cloud connection...
python test_tidb_connection.py
if errorlevel 1 (
    echo.
    echo [ERROR] Database connection failed!
    echo Please check your .env configuration and TiDB Cloud credentials.
    echo.
    echo Troubleshooting:
    echo   1. Verify credentials in TiDB Cloud console
    echo   2. Download CA certificate: https://letsencrypt.org/certs/isrgrootx1.pem
    echo   3. Save as ca.pem in project root
    echo   4. Update DB_SSL_CA=ca.pem in .env
    echo   5. Add your IP to whitelist in TiDB console
    echo.
    pause
    exit /b 1
)
echo.

echo [Step 6/8] Running database migrations...
python manage.py makemigrations rbac_app
python manage.py migrate
if errorlevel 1 (
    echo [ERROR] Migration failed
    pause
    exit /b 1
)
echo Done.
echo.

echo [Step 7/8] Seeding sample data...
python manage.py seed_data
if errorlevel 1 (
    echo [WARNING] Data seeding failed
    echo You can seed data later with: python manage.py seed_data
)
echo.

echo [Step 8/8] Creating superuser (optional)...
echo.
set /p create_super="Do you want to create a superuser? (Y/N): "
if /i "%create_super%"=="Y" (
    python manage.py createsuperuser
)
echo.

echo ============================================
echo Setup completed successfully!
echo ============================================
echo.
echo Your RBAC system is now connected to TiDB Cloud!
echo.
echo Connection Details:
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(f'  Host: {os.getenv(\"DB_HOST\")}'); print(f'  Database: {os.getenv(\"DB_NAME\")}'); print(f'  User: {os.getenv(\"DB_USER\")}')"
echo.
echo To start the development server:
echo   python manage.py runserver
echo.
echo Then visit:
echo   http://127.0.0.1:8000/admin/
echo.
echo Default credentials (if you ran seed_data):
echo   Username: admin
echo   Password: password123
echo.
echo To run example usage:
echo   python example_usage.py
echo.
pause
