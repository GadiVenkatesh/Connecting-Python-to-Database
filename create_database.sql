-- Create database for RBAC Organization Management System
CREATE DATABASE IF NOT EXISTS rbac_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- Select the database
USE rbac_db;

-- Show success message
SELECT 'Database rbac_db created successfully!' AS message;

-- Show all databases to confirm
SHOW DATABASES LIKE 'rbac_db';
