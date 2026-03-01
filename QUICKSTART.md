# Quick Start Guide

Get the RBAC Organization Management System running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- MySQL 8.0+ installed and running
- Terminal/Command Prompt access

## Setup (Automatic)

### Windows

```bash
cd C:\Users\gvenkatesh\rbac_system
setup.bat
```

### Linux/Mac

```bash
cd /path/to/rbac_system
chmod +x setup.sh
./setup.sh
```

The setup script will:
1. Create virtual environment
2. Install dependencies
3. Create .env file
4. Run migrations
5. Seed sample data

## Setup (Manual)

### 1. Create MySQL Database

```sql
CREATE DATABASE rbac_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update:

```env
DB_NAME=rbac_db
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

### 3. Install & Initialize

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Seed sample data
python manage.py seed_data
```

## Start Development Server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000/admin/**

## Test Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | password123 | Administrator (all orgs) |
| john.doe | password123 | Developer (all orgs) |
| bob.manager | password123 | Manager (all orgs) |

## Quick Test

### Test 1: Run Example Script

```bash
python example_usage.py
```

This demonstrates all system features.

### Test 2: Django Shell

```bash
python manage.py shell
```

```python
# Import models
from rbac_app.models import User, Organization, Pool
from rbac_app.managers import RBACManager

# Get a user
user = User.objects.get(username='john.doe')

# Check organizations
orgs = user.get_organizations()
print(f"User belongs to {orgs.count()} organizations")

# Check permissions
org = Organization.objects.first()
has_perm = RBACManager.user_has_permission(user, org, 'pool.create')
print(f"Has pool.create permission: {has_perm}")

# View pool hierarchy
pools = Pool.objects.filter(organization=org, parent=None)
for pool in pools:
    print(f"Root pool: {pool.name}")
    for child in pool.children.all():
        print(f"  └─ {child.name}")
```

### Test 3: Admin Interface

1. Navigate to: http://127.0.0.1:8000/admin/
2. Login: admin / password123
3. Explore:
   - Users
   - Organizations
   - Roles
   - Permissions
   - Pools (hierarchical)
   - User-Organization-Role assignments

## Sample Data Overview

### Organizations (3)
- TechCorp Solutions (TECH)
- Healthcare Systems Inc (HEALTH)
- Finance Group LLC (FIN)

### Users (5)
- admin (Administrator in all orgs)
- john.doe (Developer in all orgs)
- jane.smith (Developer in all orgs)
- bob.manager (Manager in all orgs)
- alice.dev (Viewer in all orgs)

### Roles per Organization (4)
- Administrator (all permissions)
- Manager (most permissions)
- Developer (limited permissions)
- Viewer (read-only permissions)

### Permissions (14)
- user.create, user.read, user.update, user.delete
- organization.manage, organization.read
- pool.create, pool.read, pool.update, pool.delete
- role.manage, role.assign
- report.view, audit.view

### Pool Hierarchy (per org)
```
Engineering
├── Backend
│   ├── API
│   └── Database
└── Frontend

Operations
└── DevOps
```

## Common Commands

### Create Superuser

```bash
python manage.py createsuperuser
```

### Reset Database

```bash
python manage.py seed_data --clear
```

### Make Model Changes

```bash
python manage.py makemigrations
python manage.py migrate
```

### Run Tests

```bash
python manage.py test rbac_app
```

## Usage Examples

### Create New Organization

```python
from rbac_app.managers import OrganizationManager

org = OrganizationManager.create_organization(
    name='New Company',
    code='NEWCO',
    description='Description'
)
```

### Assign Role to User

```python
from rbac_app.models import User, Organization, Role
from rbac_app.managers import RBACManager

user = User.objects.get(username='john.doe')
org = Organization.objects.get(code='TECH')
role = Role.objects.get(name='Developer', organization=org)

RBACManager.assign_role_to_user(user, org, role)
```

### Create Pool Hierarchy

```python
from rbac_app.managers import PoolManager

org = Organization.objects.get(code='TECH')

# Root pool
engineering = PoolManager.create_pool(
    name='Engineering',
    organization=org,
    settings={'budget': 1000000}
)

# Child pool
backend = PoolManager.create_pool(
    name='Backend',
    organization=org,
    parent=engineering,
    settings={'team_size': 10}
)

# Check inherited settings
print(backend.get_inherited_settings())
# Output: {'budget': 1000000, 'team_size': 10}
```

### Check Permissions

```python
from rbac_app.managers import RBACManager

user = User.objects.get(username='john.doe')
org = Organization.objects.get(code='TECH')

# Check single permission
has_perm = RBACManager.user_has_permission(user, org, 'pool.create')

# Get all permissions
perms = RBACManager.get_user_permissions(user, org)
for perm in perms:
    print(perm.code)
```

## Troubleshooting

### MySQL Connection Error

**Problem**: `Can't connect to MySQL server`

**Solution**:
1. Ensure MySQL is running
2. Check credentials in `.env`
3. Test connection: `mysql -u root -p`

### Migration Error

**Problem**: `No such table: rbac_app_user`

**Solution**:
```bash
python manage.py migrate
```

### Import Error

**Problem**: `No module named 'rbac_app'`

**Solution**:
1. Ensure virtual environment is activated
2. Install requirements: `pip install -r requirements.txt`

### Permission Denied (Linux/Mac)

**Problem**: `Permission denied: setup.sh`

**Solution**:
```bash
chmod +x setup.sh
./setup.sh
```

## Next Steps

1. **Explore Admin Interface**: Navigate through all models
2. **Run Example Script**: See all features in action
3. **Read Full Documentation**: Check README.md
4. **Review Database Schema**: See DATABASE_SCHEMA.md
5. **Build Your Application**: Start integrating with your project

## Need Help?

- Full documentation: `README.md`
- Database schema: `DATABASE_SCHEMA.md`
- Example code: `example_usage.py`
- Sample data command: `rbac_app/management/commands/seed_data.py`

---

**Ready to build?** Start with `python example_usage.py` to see everything in action!
