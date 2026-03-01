#!/bin/bash
# Setup script for RBAC Organization Management System (Linux/Mac)

set -e  # Exit on error

echo "========================================"
echo "RBAC Organization Management System"
echo "Setup Script"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/7] Creating virtual environment..."
python3 -m venv venv
echo "Done."
echo ""

echo "[2/7] Activating virtual environment..."
source venv/bin/activate
echo "Done."
echo ""

echo "[3/7] Installing dependencies..."
pip install -r requirements.txt
echo "Done."
echo ""

echo "[4/7] Creating .env file from template..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please edit it with your database credentials."
else
    echo ".env file already exists, skipping..."
fi
echo "Done."
echo ""

echo "[5/7] Creating migrations..."
python manage.py makemigrations
echo "Done."
echo ""

echo "[6/7] Running migrations..."
python manage.py migrate
echo "Done."
echo ""

echo "[7/7] Seeding database with sample data..."
python manage.py seed_data || echo "Warning: Failed to seed data. You can run 'python manage.py seed_data' manually later"
echo "Done."
echo ""

echo "========================================"
echo "Setup completed successfully!"
echo "========================================"
echo ""
echo "To start the development server:"
echo "  python manage.py runserver"
echo ""
echo "To access the admin interface:"
echo "  URL: http://127.0.0.1:8000/admin/"
echo "  Username: admin"
echo "  Password: password123"
echo ""
echo "To run example usage:"
echo "  python example_usage.py"
echo ""
