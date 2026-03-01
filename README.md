# Role-Based Organization Management System

A comprehensive Django-based Role-Based Access Control (RBAC) system with hierarchical organization and pool management.

## Features

- **Multi-tenant Organizations**: Support for multiple isolated organizations
- **Role-Based Access Control**: Flexible permission system with role assignments
- **Hierarchical Pools**: Multi-level parent-child pool structure with inheritance
- **Pool Inheritance**: Child pools inherit settings from parent pools
- **Organization-Scoped Roles**: Users can have different roles in different organizations
- **Granular Permissions**: Fine-grained permission system (create, read, update, delete)
- **MySQL Database**: Production-ready MySQL backend
- **Django Admin**: Comprehensive admin interface for management

## Technology Stack

- **Python**: 3.8+
- **Django**: 4.2+
- **Database**: MySQL 8.0+
- **ORM**: Django ORM

## Architecture

### Database Schema

```
┌─────────────┐         ┌──────────────────┐         ┌──────────────┐
│    User     │────────▶│ UserOrgRole      │◀────────│     Role     │
└─────────────┘         └──────────────────┘         └──────────────┘
                               │                              │
                               │                              │
                               ▼                              ▼
                        ┌─────────────┐            ┌──────────────────┐
                        │Organization │            │ RolePermission   │
                        └─────────────┘            └──────────────────┘
                               │                              │
                               │                              ▼
                               │                      ┌──────────────┐
                               │                      │ Permission   │
                               │                      └──────────────┘
                               ▼
                        ┌─────────────┐
                        │    Pool     │──┐
                        │  (parent)   │◀─┘ Self-referencing
                        └─────────────┘
```

### Core Models

1. **User**: Custom user model with email and profile information
2. **Organization**: Represents organizations/tenants
3. **Permission**: Granular permissions (e.g., 'user.create', 'pool.read')
4. **Role**: Roles containing multiple permissions, scoped to organizations
5. **Pool**: Hierarchical structure with parent-child relationships
6. **UserOrganizationRole**: Junction table for user-org-role assignments
7. **RolePermission**: Junction table for role-permission assignments

## Installation

### Prerequisites

- Python 3.8 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
cd C:\Users\gvenkatesh\rbac_system
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup MySQL Database

1. Create a MySQL database:

```sql
CREATE DATABASE rbac_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rbac_user'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON rbac_db.* TO 'rbac_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 5: Configure Environment Variables

1. Copy the example environment file:

```bash
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac
```

2. Edit `.env` and update with your database credentials:

```env
DB_NAME=rbac_db
DB_USER=rbac_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=3306
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True
```

### Step 6: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### Step 8: Seed Sample Data

```bash
python manage.py seed_data
```

This will create:
- 3 sample organizations (TechCorp, Healthcare Systems, Finance Group)
- 5 sample users (admin, john.doe, jane.smith, bob.manager, alice.dev)
- 14 permissions (user.*, organization.*, pool.*, role.*, report.view, audit.view)
- 12 roles (4 roles per organization: Administrator, Manager, Developer, Viewer)
- 21 hierarchical pools across 3 organizations
- User-role assignments

**Test Credentials:**
- Username: `admin`, Password: `password123`
- Username: `john.doe`, Password: `password123`
- Username: `bob.manager`, Password: `password123`

### Step 9: Run Development Server

```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/admin/`

## Usage Examples

### Example 1: Create Organization with Roles

```python
from rbac_app.models import User, Organization, Permission, Role
from rbac_app.managers import OrganizationManager, RBACManager

# Create organization
org = OrganizationManager.create_organization(
    name='My Company',
    code='MYCO',
    description='My company description'
)

# Create role with permissions
role = OrganizationManager.create_role_with_permissions(
    organization=org,
    role_name='Developer',
    permission_codes=['user.read', 'pool.create', 'pool.update'],
    description='Developer role'
)

# Create user and assign role
user = User.objects.create_user(
    username='developer1',
    email='dev@example.com',
    password='password'
)

RBACManager.assign_role_to_user(user, org, role)
```

### Example 2: Check User Permissions

```python
from rbac_app.managers import RBACManager

# Check if user has specific permission
has_permission = RBACManager.user_has_permission(
    user,
    organization,
    'pool.create'
)

# Get all user permissions
permissions = RBACManager.get_user_permissions(user, organization)
for perm in permissions:
    print(f"{perm.code}: {perm.name}")
```

### Example 3: Create Hierarchical Pools

```python
from rbac_app.managers import PoolManager

# Create root pool
engineering = PoolManager.create_pool(
    name='Engineering',
    organization=org,
    settings={'budget': 1000000, 'priority': 'high'}
)

# Create child pool
backend = PoolManager.create_pool(
    name='Backend',
    organization=org,
    parent=engineering,
    settings={'tech_stack': 'Django', 'team_size': 10}
)

# Create grandchild pool
api = PoolManager.create_pool(
    name='API',
    organization=org,
    parent=backend,
    settings={'version': 'v2'}
)
```

### Example 4: Work with Pool Hierarchy

```python
# Get inherited settings (includes parent settings)
settings = api.get_inherited_settings()
# Result: {'budget': 1000000, 'priority': 'high', 'tech_stack': 'Django', 'team_size': 10, 'version': 'v2'}

# Get all ancestors
ancestors = api.get_ancestors()
for ancestor in ancestors:
    print(ancestor.name)  # Prints: Backend, Engineering

# Get all descendants
descendants = engineering.get_descendants()
# Returns: [backend, api]

# Get root of hierarchy
root = api.get_root()  # Returns: engineering

# Move pool to new parent
PoolManager.move_pool(api, new_parent_pool)

# Get pool tree structure
tree = PoolManager.get_pool_tree(organization)
```

### Example 5: Query User's Organizations and Roles

```python
user = User.objects.get(username='john.doe')

# Get all organizations user belongs to
organizations = user.get_organizations()

# Get user's roles in specific organization
roles = user.get_roles_in_organization(org)

# Check permission in organization
has_perm = user.has_permission_in_org(org, 'user.create')
```

### Example 6: Organization Statistics

```python
from rbac_app.managers import OrganizationManager

stats = OrganizationManager.get_organization_statistics(org)
print(stats)
# {
#     'user_count': 10,
#     'role_count': 4,
#     'pool_count': 15,
#     'active_users': 8,
#     'root_pools': 3
# }
```

## Running Example Script

To see all features in action:

```bash
python example_usage.py
```

This demonstrates:
- Permission checking
- Hierarchical pool structure
- Pool inheritance
- Pool queries (ancestors, descendants, siblings)
- Moving pools
- Organization statistics
- User organizations and roles

## Management Commands

### Seed Database with Sample Data

```bash
python manage.py seed_data
```

Options:
- `--clear`: Clear existing data before seeding

```bash
python manage.py seed_data --clear
```

## API Reference

### RBACManager

Helper class for RBAC operations:

- `assign_role_to_user(user, organization, role, assigned_by=None)`
- `remove_role_from_user(user, organization, role)`
- `user_has_permission(user, organization, permission_code)`
- `get_user_permissions(user, organization)`

### PoolManager

Helper class for pool hierarchy operations:

- `create_pool(name, organization, parent=None, description='', settings=None)`
- `move_pool(pool, new_parent)`
- `get_pool_tree(organization, root_pool=None)`
- `get_effective_settings(pool)`

### OrganizationManager

Helper class for organization operations:

- `create_organization(name, code, description='')`
- `create_role_with_permissions(organization, role_name, permission_codes, description='')`
- `get_organization_statistics(organization)`

## Model Methods

### User Model

- `get_organizations()`: Get all organizations user belongs to
- `get_roles_in_organization(organization)`: Get roles in specific org
- `has_permission_in_org(organization, permission_code)`: Check permission

### Organization Model

- `get_users()`: Get all users in organization
- `get_user_roles(user)`: Get roles for specific user

### Pool Model

- `get_ancestors()`: Get all ancestor pools
- `get_root()`: Get root pool
- `get_descendants()`: Get all descendant pools
- `get_siblings()`: Get sibling pools
- `get_inherited_settings()`: Get settings including inherited
- `is_ancestor_of(other_pool)`: Check ancestor relationship
- `is_descendant_of(other_pool)`: Check descendant relationship

### Role Model

- `add_permission(permission)`: Add permission to role
- `remove_permission(permission)`: Remove permission from role
- `has_permission(permission_code)`: Check if role has permission

## Project Structure

```
rbac_system/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── example_usage.py
├── rbac_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── rbac_app/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── managers.py
    ├── management/
    │   ├── __init__.py
    │   └── commands/
    │       ├── __init__.py
    │       └── seed_data.py
    └── migrations/
```

## Database Tables

| Table | Description |
|-------|-------------|
| `users` | User accounts |
| `organizations` | Organizations/tenants |
| `permissions` | Granular permissions |
| `roles` | Roles with permissions |
| `pools` | Hierarchical pool structure |
| `user_organization_roles` | User-org-role assignments |
| `role_permissions` | Role-permission assignments |

## Key Features Explained

### Multi-level Pool Hierarchy

Pools support unlimited nesting depth:

```
Engineering (Level 0)
├── Backend (Level 1)
│   ├── API (Level 2)
│   └── Database (Level 2)
└── Frontend (Level 1)
    ├── Web (Level 2)
    └── Mobile (Level 2)
```

### Pool Inheritance

Child pools inherit settings from parents:

```python
# Parent settings
engineering.settings = {'budget': 1000000, 'priority': 'high'}

# Child settings
backend.settings = {'tech_stack': 'Django'}

# Inherited settings (combines parent + child)
backend.get_inherited_settings()
# Returns: {'budget': 1000000, 'priority': 'high', 'tech_stack': 'Django'}
```

### Organization-Scoped Roles

Users can have different roles in different organizations:

```python
# John is a Developer in TechCorp
RBACManager.assign_role_to_user(john, techcorp, developer_role)

# John is an Administrator in Acme Corp
RBACManager.assign_role_to_user(john, acmecorp, admin_role)
```

## Security Considerations

1. **Password Storage**: Uses Django's built-in password hashing
2. **Permission Validation**: All role assignments validate organization scope
3. **Circular Reference Prevention**: Pool hierarchy prevents circular references
4. **SQL Injection**: Django ORM protects against SQL injection
5. **Environment Variables**: Sensitive data stored in `.env` file

## Performance Optimization

1. **Database Indexes**: Strategic indexes on foreign keys and lookup fields
2. **Denormalized Fields**: `level` and `path` fields for faster queries
3. **Select Related**: Use `.select_related()` for foreign key queries
4. **Prefetch Related**: Use `.prefetch_related()` for many-to-many queries

## Troubleshooting

### Database Connection Error

```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```

**Solution**: Check MySQL is running and credentials in `.env` are correct.

### Migration Error

```
django.db.migrations.exceptions.InconsistentMigrationHistory
```

**Solution**: Clear migrations and recreate:

```bash
python manage.py migrate --fake rbac_app zero
python manage.py migrate rbac_app
```

### Import Error

```
ModuleNotFoundError: No module named 'rbac_app'
```

**Solution**: Ensure Django environment is properly set up in scripts:

```python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rbac_project.settings')
django.setup()
```

## Testing

Run Django tests:

```bash
python manage.py test rbac_app
```

## Production Deployment

### Settings Changes

1. Set `DEBUG = False` in settings.py
2. Generate strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS`
4. Setup proper database credentials
5. Use environment-specific settings

### Database

1. Use connection pooling
2. Setup regular backups
3. Configure read replicas for scaling
4. Monitor slow queries

### Security

1. Use HTTPS
2. Enable CSRF protection
3. Configure CORS properly
4. Setup rate limiting
5. Regular security updates

## License

This project is provided as-is for educational and commercial use.

## Support

For issues and questions, refer to the example scripts and documentation.

---

**Author**: RBAC System Development Team
**Version**: 1.0.0
**Last Updated**: 2024
