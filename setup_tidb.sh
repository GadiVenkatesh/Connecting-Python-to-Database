#!/bin/bash
# TiDB Cloud Setup Script for Linux/Mac

set -e  # Exit on error

echo "============================================"
echo "RBAC System - TiDB Cloud Setup"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[Step 1/8] Checking environment configuration..."
if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "[ACTION REQUIRED] Please edit .env file with your TiDB Cloud credentials:"
    echo "  DB_NAME=test"
    echo "  DB_USER=your_cluster_id.root"
    echo "  DB_PASSWORD=your_password"
    echo "  DB_HOST=gateway01.xxxxx.prod.aws.tidbcloud.com"
    echo "  DB_PORT=4000"
    echo "  DB_SSL_CA=ca.pem"
    echo ""
    echo "After editing .env, press Enter to continue..."
    read
fi

echo "[Step 2/8] Creating virtual environment..."
if [ ! -d venv ]; then
    python3 -m venv venv
    echo "Done."
else
    echo "Virtual environment already exists, skipping..."
fi
echo ""

echo "[Step 3/8] Activating virtual environment..."
source venv/bin/activate
echo ""

echo "[Step 4/8] Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "Done."
echo ""

echo "[Step 5/8] Testing TiDB Cloud connection..."
python test_tidb_connection.py
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Database connection failed!"
    echo "Please check your .env configuration and TiDB Cloud credentials."
    echo ""
    echo "Troubleshooting:"
    echo "  1. Verify credentials in TiDB Cloud console"
    echo "  2. Download CA certificate:"
    echo "     wget https://letsencrypt.org/certs/isrgrootx1.pem -O ca.pem"
    echo "  3. Update DB_SSL_CA=ca.pem in .env"
    echo "  4. Add your IP to whitelist in TiDB console"
    echo ""
    exit 1
fi
echo ""

echo "[Step 6/8] Running database migrations..."
python manage.py makemigrations rbac_app
python manage.py migrate
echo "Done."
echo ""

echo "[Step 7/8] Seeding sample data..."
python manage.py seed_data || echo "[WARNING] Data seeding failed. You can seed later with: python manage.py seed_data"
echo ""

echo "[Step 8/8] Creating superuser (optional)..."
echo ""
read -p "Do you want to create a superuser? (y/n): " create_super
if [[ $create_super =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi
echo ""

echo "============================================"
echo "Setup completed successfully!"
echo "============================================"
echo ""
echo "Your RBAC system is now connected to TiDB Cloud!"
echo ""
echo "Connection Details:"
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(f'  Host: {os.getenv(\"DB_HOST\")}'); print(f'  Database: {os.getenv(\"DB_NAME\")}'); print(f'  User: {os.getenv(\"DB_USER\")}')"
echo ""
echo "To start the development server:"
echo "  python manage.py runserver"
echo ""
echo "Then visit:"
echo "  http://127.0.0.1:8000/admin/"
echo ""
echo "Default credentials (if you ran seed_data):"
echo "  Username: admin"
echo "  Password: password123"
echo ""
echo "To run example usage:"
echo "  python example_usage.py"
echo ""
