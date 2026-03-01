# Database Schema Documentation

## Overview

The RBAC Organization Management System uses MySQL database with 7 main tables that support multi-tenant organizations, role-based access control, and hierarchical pool structures.

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USERS TABLE                              │
│  - id (PK)                                                       │
│  - username (UNIQUE)                                             │
│  - email (UNIQUE)                                                │
│  - password                                                      │
│  - first_name, last_name                                         │
│  - phone, is_active                                              │
│  - created_at, updated_at                                        │
└─────────────────────────────────────────────────────────────────┘
         │                                    │
         │ 1                                  │ 1
         │                                    │
         │ N                                  │ N
         ▼                                    ▼
┌──────────────────────────┐        ┌──────────────────────────┐
│ USER_ORGANIZATION_ROLES  │        │   ORGANIZATIONS TABLE    │
│  - id (PK)               │        │  - id (PK)               │
│  - user_id (FK)          │◀──────▶│  - name (UNIQUE)         │
│  - organization_id (FK)  │   N:1  │  - code (UNIQUE)         │
│  - role_id (FK)          │        │  - description           │
│  - assigned_at           │        │  - is_active             │
│  - assigned_by (FK)      │        │  - created_at            │
│  UNIQUE(user, org, role) │        │  - updated_at            │
└──────────────────────────┘        └──────────────────────────┘
         │                                    │
         │ N                                  │ 1
         │                                    │
         │ 1                                  │ N
         ▼                                    ▼
┌──────────────────────────┐        ┌──────────────────────────┐
│     ROLES TABLE          │        │     POOLS TABLE          │
│  - id (PK)               │        │  - id (PK)               │
│  - name                  │        │  - name                  │
│  - organization_id (FK)  │        │  - organization_id (FK)  │
│  - description           │        │  - parent_id (FK, SELF)  │──┐
│  - is_active             │        │  - description           │  │
│  - created_at            │        │  - settings (JSON)       │  │
│  - updated_at            │        │  - level (computed)      │  │
│  UNIQUE(name, org)       │        │  - path (computed)       │  │
└──────────────────────────┘        │  - is_active             │  │
         │                          │  - created_at            │  │
         │ 1                        │  - updated_at            │  │
         │                          │  UNIQUE(name, org, parent)│ │
         │ N                        └──────────────────────────┘  │
         ▼                                    │                   │
┌──────────────────────────┐                 │                   │
│  ROLE_PERMISSIONS TABLE  │                 └───────────────────┘
│  - id (PK)               │                 Self-Reference (parent)
│  - role_id (FK)          │
│  - permission_id (FK)    │
│  - granted_at            │
│  UNIQUE(role, permission)│
└──────────────────────────┘
         │
         │ N
         │
         │ 1
         ▼
┌──────────────────────────┐
│   PERMISSIONS TABLE      │
│  - id (PK)               │
│  - code (UNIQUE)         │
│  - name                  │
│  - description           │
│  - resource              │
│  - action                │
│  - created_at            │
└──────────────────────────┘
```

## Table Details

### 1. users

Stores user account information. Extends Django's AbstractUser model.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| username | VARCHAR(150) | UNIQUE, NOT NULL | Login username |
| email | VARCHAR(254) | UNIQUE, NOT NULL | Email address |
| password | VARCHAR(128) | NOT NULL | Hashed password |
| first_name | VARCHAR(150) | NULL | User's first name |
| last_name | VARCHAR(150) | NULL | User's last name |
| phone | VARCHAR(20) | NULL | Phone number |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |
| is_staff | BOOLEAN | DEFAULT FALSE | Staff access flag |
| is_superuser | BOOLEAN | DEFAULT FALSE | Superuser flag |
| created_at | DATETIME | NOT NULL | Account creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- PRIMARY KEY (id)
- UNIQUE INDEX (username)
- UNIQUE INDEX (email)

**Relationships:**
- One-to-Many with user_organization_roles
- Many-to-Many with organizations (through user_organization_roles)

---

### 2. organizations

Stores organization/tenant information. Supports multi-tenancy.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| name | VARCHAR(255) | UNIQUE, NOT NULL | Organization name |
| code | VARCHAR(50) | UNIQUE, NOT NULL | Unique org code |
| description | TEXT | NULL | Organization description |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- PRIMARY KEY (id)
- UNIQUE INDEX (name)
- UNIQUE INDEX (code)

**Relationships:**
- One-to-Many with roles
- One-to-Many with pools
- Many-to-Many with users (through user_organization_roles)

---

### 3. permissions

Stores granular permissions that can be assigned to roles.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| code | VARCHAR(100) | UNIQUE, NOT NULL | Permission code (e.g., 'user.create') |
| name | VARCHAR(255) | NOT NULL | Human-readable name |
| description | TEXT | NULL | Permission description |
| resource | VARCHAR(100) | NOT NULL | Resource type (e.g., 'user', 'pool') |
| action | VARCHAR(50) | NOT NULL | Action (e.g., 'create', 'read', 'update') |
| created_at | DATETIME | NOT NULL | Creation timestamp |

**Indexes:**
- PRIMARY KEY (id)
- UNIQUE INDEX (code)
- INDEX (resource, action)

**Relationships:**
- Many-to-Many with roles (through role_permissions)

**Example Permissions:**
```
user.create    - Create new users
user.read      - View user information
user.update    - Modify user information
user.delete    - Delete users
pool.create    - Create new pools
pool.read      - View pool information
organization.manage - Manage organization
```

---

### 4. roles

Stores roles that contain multiple permissions, scoped to organizations.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| name | VARCHAR(255) | NOT NULL | Role name |
| organization_id | BIGINT | FOREIGN KEY, NOT NULL | Parent organization |
| description | TEXT | NULL | Role description |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Constraints:**
- UNIQUE (name, organization_id) - Role names unique within organization

**Indexes:**
- PRIMARY KEY (id)
- FOREIGN KEY (organization_id) REFERENCES organizations(id)
- INDEX (organization_id, name)

**Relationships:**
- Many-to-One with organizations
- Many-to-Many with permissions (through role_permissions)
- Many-to-Many with users (through user_organization_roles)

---

### 5. pools

Stores hierarchical pool structure with self-referencing parent relationship.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| name | VARCHAR(255) | NOT NULL | Pool name |
| organization_id | BIGINT | FOREIGN KEY, NOT NULL | Parent organization |
| parent_id | BIGINT | FOREIGN KEY, NULL | Parent pool (NULL for root) |
| description | TEXT | NULL | Pool description |
| settings | JSON | DEFAULT '{}' | Custom pool settings (inheritable) |
| level | INT | NOT NULL | Hierarchy level (0 for root) |
| path | VARCHAR(1000) | NOT NULL | Full path (e.g., "Eng > Backend > API") |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Constraints:**
- UNIQUE (name, organization_id, parent_id) - Unique names per parent

**Indexes:**
- PRIMARY KEY (id)
- FOREIGN KEY (organization_id) REFERENCES organizations(id)
- FOREIGN KEY (parent_id) REFERENCES pools(id)
- INDEX (organization_id, parent_id)
- INDEX (path)

**Relationships:**
- Many-to-One with organizations
- Self-Referencing: Many-to-One with pools (parent)
- One-to-Many with pools (children)

**Hierarchy Example:**
```
Engineering (level=0, path="Engineering")
├── Backend (level=1, path="Engineering > Backend")
│   ├── API (level=2, path="Engineering > Backend > API")
│   └── Database (level=2, path="Engineering > Backend > Database")
└── Frontend (level=1, path="Engineering > Frontend")
```

**Settings Inheritance Example:**
```python
# Parent pool
engineering.settings = {'budget': 1000000, 'priority': 'high'}

# Child pool
backend.settings = {'tech_stack': 'Django', 'team_size': 10}

# Inherited settings (parent + child merged)
backend.get_inherited_settings()
# Returns: {
#     'budget': 1000000,
#     'priority': 'high',
#     'tech_stack': 'Django',
#     'team_size': 10
# }
```

---

### 6. user_organization_roles

Junction table for many-to-many relationship between users, organizations, and roles.
Represents a user's role assignment within a specific organization.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| user_id | BIGINT | FOREIGN KEY, NOT NULL | User being assigned |
| organization_id | BIGINT | FOREIGN KEY, NOT NULL | Organization context |
| role_id | BIGINT | FOREIGN KEY, NOT NULL | Role being assigned |
| assigned_at | DATETIME | NOT NULL | Assignment timestamp |
| assigned_by | BIGINT | FOREIGN KEY, NULL | User who made assignment |

**Constraints:**
- UNIQUE (user_id, organization_id, role_id) - One assignment per user-org-role combo
- Role must belong to the same organization (enforced in application)

**Indexes:**
- PRIMARY KEY (id)
- FOREIGN KEY (user_id) REFERENCES users(id)
- FOREIGN KEY (organization_id) REFERENCES organizations(id)
- FOREIGN KEY (role_id) REFERENCES roles(id)
- FOREIGN KEY (assigned_by) REFERENCES users(id)
- INDEX (user_id, organization_id)
- INDEX (organization_id, role_id)

**Relationships:**
- Many-to-One with users (user_id)
- Many-to-One with organizations
- Many-to-One with roles
- Many-to-One with users (assigned_by)

**Usage Example:**
```
User "john.doe" has role "Developer" in organization "TechCorp"
User "john.doe" has role "Administrator" in organization "AcmeCorp"
```

---

### 7. role_permissions

Junction table for many-to-many relationship between roles and permissions.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| role_id | BIGINT | FOREIGN KEY, NOT NULL | Role receiving permission |
| permission_id | BIGINT | FOREIGN KEY, NOT NULL | Permission being granted |
| granted_at | DATETIME | NOT NULL | Grant timestamp |

**Constraints:**
- UNIQUE (role_id, permission_id) - One grant per role-permission combo

**Indexes:**
- PRIMARY KEY (id)
- FOREIGN KEY (role_id) REFERENCES roles(id)
- FOREIGN KEY (permission_id) REFERENCES permissions(id)
- INDEX (role_id, permission_id)

**Relationships:**
- Many-to-One with roles
- Many-to-One with permissions

---

## Key Relationships

### User → Organizations (Many-to-Many)

A user can belong to multiple organizations with different roles in each:

```
User "alice"
├── Organization "TechCorp"    → Role "Developer"
├── Organization "Healthcare"  → Role "Administrator"
└── Organization "Finance"     → Role "Viewer"
```

### Organization → Pools (One-to-Many with Hierarchy)

An organization contains multiple pools in a hierarchical structure:

```
Organization "TechCorp"
├── Pool "Engineering" (root)
│   ├── Pool "Backend"
│   │   ├── Pool "API"
│   │   └── Pool "Database"
│   └── Pool "Frontend"
└── Pool "Operations" (root)
    └── Pool "DevOps"
```

### Role → Permissions (Many-to-Many)

A role contains multiple permissions:

```
Role "Developer"
├── Permission "user.read"
├── Permission "pool.create"
├── Permission "pool.read"
└── Permission "pool.update"

Role "Administrator"
├── (all permissions)
```

---

## SQL Examples

### Query 1: Get all organizations for a user

```sql
SELECT o.*
FROM organizations o
JOIN user_organization_roles uor ON o.id = uor.organization_id
JOIN users u ON uor.user_id = u.id
WHERE u.username = 'john.doe';
```

### Query 2: Get all permissions for a user in an organization

```sql
SELECT DISTINCT p.*
FROM permissions p
JOIN role_permissions rp ON p.id = rp.permission_id
JOIN roles r ON rp.role_id = r.id
JOIN user_organization_roles uor ON r.id = uor.role_id
JOIN users u ON uor.user_id = u.id
JOIN organizations o ON uor.organization_id = o.id
WHERE u.username = 'john.doe'
  AND o.code = 'TECH';
```

### Query 3: Get pool hierarchy for an organization

```sql
WITH RECURSIVE pool_hierarchy AS (
  -- Base case: root pools
  SELECT id, name, parent_id, level, path, 0 as depth
  FROM pools
  WHERE organization_id = 1 AND parent_id IS NULL

  UNION ALL

  -- Recursive case: child pools
  SELECT p.id, p.name, p.parent_id, p.level, p.path, ph.depth + 1
  FROM pools p
  JOIN pool_hierarchy ph ON p.parent_id = ph.id
)
SELECT * FROM pool_hierarchy
ORDER BY path;
```

### Query 4: Check if user has specific permission

```sql
SELECT EXISTS(
  SELECT 1
  FROM permissions p
  JOIN role_permissions rp ON p.id = rp.permission_id
  JOIN roles r ON rp.role_id = r.id
  JOIN user_organization_roles uor ON r.id = uor.role_id
  WHERE uor.user_id = 1
    AND uor.organization_id = 1
    AND p.code = 'user.create'
) as has_permission;
```

### Query 5: Get all descendants of a pool

```sql
WITH RECURSIVE pool_descendants AS (
  -- Base case: starting pool
  SELECT id, name, parent_id, level
  FROM pools
  WHERE id = 5

  UNION ALL

  -- Recursive case: children
  SELECT p.id, p.name, p.parent_id, p.level
  FROM pools p
  JOIN pool_descendants pd ON p.parent_id = pd.id
)
SELECT * FROM pool_descendants
WHERE id != 5;  -- Exclude the starting pool
```

---

## Data Integrity Rules

### Enforced by Database

1. **Foreign Key Constraints**: All foreign keys have ON DELETE CASCADE or ON DELETE SET NULL
2. **Unique Constraints**: Prevent duplicate usernames, emails, org codes, etc.
3. **Not Null Constraints**: Ensure required fields are populated

### Enforced by Application (Django)

1. **Circular Reference Prevention**: Pools cannot be their own ancestor
2. **Organization Scoping**: Roles must belong to same organization as user assignment
3. **Password Hashing**: Passwords are automatically hashed before storage
4. **Automatic Timestamps**: created_at and updated_at maintained automatically
5. **Pool Path Updates**: When pool moves, all descendant paths are updated

---

## Performance Considerations

### Indexes

Strategic indexes on:
- Foreign keys for join performance
- Lookup fields (username, email, code)
- Composite indexes (organization_id + name, etc.)
- Path field for hierarchy queries

### Denormalization

- `level` field in pools (computed, speeds up hierarchy queries)
- `path` field in pools (computed, enables fast path-based searches)

### Query Optimization

- Use `.select_related()` for foreign key traversal
- Use `.prefetch_related()` for many-to-many relationships
- Use `EXISTS` subqueries for permission checks
- Use recursive CTEs for hierarchy queries

---

## Migration History

Initial migration creates all 7 tables with proper relationships and indexes.

To create fresh database:

```bash
python manage.py makemigrations
python manage.py migrate
```

To reset database:

```bash
python manage.py migrate rbac_app zero
python manage.py migrate rbac_app
```

---

**Schema Version**: 1.0.0
**Last Updated**: 2024
**Database Engine**: MySQL 8.0+
