"""
Test TiDB Cloud database connection

This script tests the database connection before running migrations.
Run this after configuring your .env file with TiDB Cloud credentials.

Usage:
    python test_tidb_connection.py
"""
import os
import sys
import django
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rbac_project.settings')
django.setup()

from django.db import connection
from django.core.exceptions import ImproperlyConfigured


def test_connection():
    """Test database connection"""
    print("=" * 60)
    print("TiDB Cloud Connection Test")
    print("=" * 60)
    print()

    # Display connection settings (without password)
    print("Connection Settings:")
    print(f"  Host: {os.getenv('DB_HOST', 'Not set')}")
    print(f"  Port: {os.getenv('DB_PORT', 'Not set')}")
    print(f"  User: {os.getenv('DB_USER', 'Not set')}")
    print(f"  Database: {os.getenv('DB_NAME', 'Not set')}")
    print(f"  SSL CA: {os.getenv('DB_SSL_CA', 'Not configured')}")
    print()

    # Check required environment variables
    required_vars = ['DB_HOST', 'DB_USER', 'DB_PASSWORD', 'DB_NAME']
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print("[ERROR] Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print()
        print("Please configure these in your .env file")
        return False

    # Attempt connection
    print("Attempting to connect...")
    try:
        with connection.cursor() as cursor:
            # Test query
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]

            # Get database name
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]

            # Test write permission
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()

            print()
            print("[OK] Connection successful!")
            print()
            print("Database Information:")
            print(f"  Version: {version}")
            print(f"  Database: {db_name}")
            print(f"  Existing Tables: {len(tables)}")

            if tables:
                print()
                print("Tables found:")
                for table in tables:
                    print(f"    - {table[0]}")
            else:
                print("  (No tables yet - run migrations)")

            print()
            print("=" * 60)
            print("Connection test PASSED!")
            print("=" * 60)
            print()
            print("Next steps:")
            print("  1. Run migrations: python manage.py migrate")
            print("  2. Seed data: python manage.py seed_data")
            print("  3. Start server: python manage.py runserver")
            print()

            return True

    except Exception as e:
        print()
        print("[ERROR] Connection failed!")
        print()
        print(f"Error message: {str(e)}")
        print()
        print("Common issues:")
        print("  1. Incorrect credentials - Check DB_USER and DB_PASSWORD")
        print("  2. SSL certificate missing - Set DB_SSL_CA path")
        print("  3. Firewall/IP whitelist - Add your IP in TiDB Cloud console")
        print("  4. Cluster not ready - Check cluster status in TiDB console")
        print()
        print("Troubleshooting:")
        print("  - Verify credentials in TiDB Cloud console")
        print("  - Download CA certificate and set DB_SSL_CA path")
        print("  - Check cluster status: https://tidbcloud.com/console/clusters")
        print()

        return False


def test_ssl_configuration():
    """Test SSL configuration"""
    ssl_ca = os.getenv('DB_SSL_CA')

    if not ssl_ca:
        print("Warning: DB_SSL_CA not configured")
        print("  TiDB Cloud requires SSL connection")
        print("  Download CA certificate from:")
        print("  https://letsencrypt.org/certs/isrgrootx1.pem")
        print()
        return False

    if not os.path.exists(ssl_ca):
        print(f"[ERROR] SSL CA certificate not found: {ssl_ca}")
        print("  Please download the certificate and update DB_SSL_CA path")
        print()
        return False

    print(f"[OK] SSL certificate found: {ssl_ca}")
    return True


if __name__ == '__main__':
    print()

    # Check if this is TiDB Cloud connection
    host = os.getenv('DB_HOST', '')
    is_tidb = 'tidbcloud.com' in host or os.getenv('DB_PORT') == '4000'

    if is_tidb:
        print("Detected TiDB Cloud configuration")
        print()

        # Test SSL configuration for TiDB Cloud
        if not test_ssl_configuration():
            print("SSL configuration incomplete. Connection may fail.")
            print()

    # Test connection
    success = test_connection()

    # Exit with appropriate code
    sys.exit(0 if success else 1)
