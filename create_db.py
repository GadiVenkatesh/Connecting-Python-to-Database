"""Create database if it doesn't exist"""
import MySQLdb
from dotenv import load_dotenv
import os

load_dotenv()

try:
    # Connect without specifying database
    conn = MySQLdb.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        port=int(os.getenv('DB_PORT', 3306))
    )
    cursor = conn.cursor()

    # Create database
    db_name = os.getenv('DB_NAME', 'rbac_db')
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    print(f"✓ Database '{db_name}' created or already exists")

    cursor.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
    print("Please ensure MySQL is running and credentials are correct in .env file")
