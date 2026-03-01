@echo off
echo ========================================
echo RBAC System - Alternative Setup
echo ========================================
echo.
echo This script assumes the database 'rbac_db' already exists.
echo.
echo Please create it manually using MySQL Workbench or command line:
echo   CREATE DATABASE IF NOT EXISTS rbac_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
echo.
echo Then update the .env file with your MySQL password.
echo.
pause
echo.
echo Starting setup...
echo.

cd /d C:\Users\gvenkatesh\rbac_system

echo [1/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [2/4] Running makemigrations...
python manage.py makemigrations rbac_app
if errorlevel 1 (
    echo.
    echo Error: Make sure your .env file has the correct MySQL password
    echo Current .env settings:
    type .env
    pause
    exit /b 1
)

echo [3/4] Running migrations...
python manage.py migrate
if errorlevel 1 (
    echo.
    echo Error: Check your database connection settings in .env
    pause
    exit /b 1
)

echo [4/4] Seeding data...
python manage.py seed_data

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the server:
echo   python manage.py runserver
echo.
echo Admin URL: http://127.0.0.1:8000/admin/
echo Username: admin
echo Password: password123
echo.
pause
