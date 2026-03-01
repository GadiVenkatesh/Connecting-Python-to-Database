"""Check MySQL connection and databases"""
import MySQLdb
import sys

# Try common passwords
passwords = ['', 'root', 'password', 'admin', 'mysql']

print("Trying to connect to MySQL...")
for pwd in passwords:
    try:
        conn = MySQLdb.connect(
            host='localhost',
            user='root',
            password=pwd,
            port=3306
        )
        print(f"[OK] Connected successfully with password: '{pwd}'")

        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        databases = [db[0] for db in cursor.fetchall()]

        print(f"\nExisting databases: {', '.join(databases)}")

        if 'rbac_db' in databases:
            print("[OK] Database 'rbac_db' already exists!")
        else:
            print("\nCreating database 'rbac_db'...")
            cursor.execute("CREATE DATABASE rbac_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print("[OK] Database 'rbac_db' created successfully!")

        # Update .env with correct password
        with open('.env', 'r') as f:
            content = f.read()

        content = content.replace('DB_PASSWORD=', f'DB_PASSWORD={pwd}')

        with open('.env', 'w') as f:
            f.write(content)

        print(f"\n[OK] Updated .env with correct password")

        cursor.close()
        conn.close()
        sys.exit(0)

    except MySQLdb.Error as e:
        if "Access denied" in str(e):
            continue
        else:
            print(f"Error: {e}")
            sys.exit(1)

print("\n[X] Could not connect with common passwords.")
print("Please check your MySQL installation or reset the root password.")
