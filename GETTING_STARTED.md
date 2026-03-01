# Getting Started with RBAC System

Welcome! This guide helps you choose the right setup for your needs.

## Which Setup Should I Use?

### 🏠 Local Development (MySQL)
**Choose if:**
- You're testing locally
- You have MySQL installed
- You don't need remote access
- You want fastest setup (5 min)

**Start here:** [QUICKSTART.md](QUICKSTART.md)

---

### ☁️ Remote/Production (TiDB Cloud)
**Choose if:**
- You need access from multiple machines
- You want cloud-hosted database
- You need scalability
- You're deploying to production

**Start here:** [TIDB_QUICKSTART.md](TIDB_QUICKSTART.md)

---

## Setup Time Comparison

| Option | Time | Best For |
|--------|------|----------|
| Local MySQL | 5 min | Local dev |
| TiDB Cloud | 10 min | Remote/Production |

---

## What's Included?

### Features
- ✅ Multi-tenant Organizations
- ✅ Role-Based Access Control (RBAC)
- ✅ Hierarchical Pools with Inheritance
- ✅ Granular Permissions System
- ✅ Django Admin Interface
- ✅ MySQL/TiDB Compatible
- ✅ Sample Data Included
- ✅ Example Scripts

### Components
- **7 Database Models**: User, Organization, Role, Permission, Pool, etc.
- **14 Built-in Permissions**: Create, read, update, delete across resources
- **4 Default Roles per Org**: Administrator, Manager, Developer, Viewer
- **Hierarchical Pools**: Unlimited nesting with settings inheritance
- **Admin Interface**: Full-featured Django admin
- **Helper Classes**: RBACManager, PoolManager, OrganizationManager

---

## Quick Setup

### Local MySQL

```bash
# 1. Navigate to project
cd rbac_system

# 2. Run setup script
# Windows:
setup.bat

# Linux/Mac:
chmod +x setup.sh && ./setup.sh

# 3. Access application
# http://localhost:8000/admin/
# Username: admin, Password: password123
```

---

### TiDB Cloud (Any Machine)

```bash
# 1. Create TiDB Cloud account (https://tidbcloud.com)
# 2. Create Serverless cluster
# 3. Get connection credentials
# 4. Download CA certificate

# 5. Navigate to project on new machine
cd rbac_system

# 6. Run TiDB setup script
# Windows:
setup_tidb.bat

# Linux/Mac:
chmod +x setup_tidb.sh && ./setup_tidb.sh

# 7. Configure .env when prompted with TiDB credentials
# 8. Access application
# http://localhost:8000/admin/
# Username: admin, Password: password123
```

---

## Test Your Setup

### 1. Test Database Connection
```bash
# For TiDB Cloud
python test_tidb_connection.py

# For Local MySQL
python manage.py check --database default
```

### 2. Access Admin Panel
```
URL: http://localhost:8000/admin/
Username: admin
Password: password123
```

### 3. Run Examples
```bash
python example_usage.py
```

---

## Project Files Overview

### Setup Scripts
- `setup.bat` / `setup.sh` - Local MySQL setup
- `setup_tidb.bat` / `setup_tidb.sh` - TiDB Cloud setup
- `test_tidb_connection.py` - Test TiDB connection

### Documentation
- `README.md` - Complete system documentation
- `QUICKSTART.md` - Local MySQL quick start (5 min)
- `TIDB_QUICKSTART.md` - TiDB Cloud quick start (10 min)
- `TIDB_CLOUD_SETUP.md` - Detailed TiDB setup
- `DEPLOYMENT.md` - Production deployment guide
- `DATABASE_SCHEMA.md` - Database schema documentation

### Code
- `manage.py` - Django management commands
- `example_usage.py` - Feature demonstrations
- `rbac_project/` - Django project configuration
- `rbac_app/` - Main application with models

### Configuration
- `.env` - Environment variables (create from `.env.example`)
- `requirements.txt` - Python dependencies
- `ca.pem` - SSL certificate (for TiDB Cloud)

---

## Next Steps After Setup

### 1. Explore the Admin Interface
- View users, organizations, roles, permissions
- See hierarchical pool structure
- Check user-role assignments

### 2. Run Example Scripts
```bash
python example_usage.py
```
This demonstrates:
- Permission checking
- Hierarchical pools
- Pool inheritance
- User management
- Organization queries

### 3. Try Django Shell
```bash
python manage.py shell
```

```python
from rbac_app.models import User, Organization, Pool
from rbac_app.managers import RBACManager, PoolManager

# Get user
user = User.objects.get(username='john.doe')

# Check permissions
org = Organization.objects.first()
has_perm = RBACManager.user_has_permission(user, org, 'pool.create')
print(f"Has permission: {has_perm}")

# View pool hierarchy
pool = Pool.objects.filter(parent=None).first()
print(f"Root pool: {pool.name}")
for child in pool.children.all():
    print(f"  - {child.name}")
```

### 4. Customize for Your Needs
- Add custom models
- Create new permissions
- Define custom roles
- Build API endpoints
- Add frontend views

---

## Common Commands Reference

```bash
# Database
python manage.py migrate              # Run migrations
python manage.py makemigrations       # Create migrations
python manage.py dbshell              # Database shell

# Data
python manage.py seed_data            # Load sample data
python manage.py seed_data --clear    # Clear and reseed
python manage.py createsuperuser      # Create admin user

# Development
python manage.py runserver            # Start dev server
python manage.py runserver 0.0.0.0:8000  # Allow network access
python manage.py shell                # Django shell

# Testing
python test_tidb_connection.py        # Test TiDB connection
python example_usage.py               # Run examples
python manage.py test rbac_app        # Run tests

# Data Export/Import
python manage.py dumpdata > data.json    # Export data
python manage.py loaddata data.json      # Import data
```

---

## Sample Data Included

After running `seed_data`:

### Organizations (3)
- TechCorp Solutions (TECH)
- Healthcare Systems Inc (HEALTH)
- Finance Group LLC (FIN)

### Users (5)
- `admin` - Administrator in all orgs
- `john.doe` - Developer in all orgs
- `jane.smith` - Developer in all orgs
- `bob.manager` - Manager in all orgs
- `alice.dev` - Viewer in all orgs

### Roles per Organization (4)
- Administrator - Full access
- Manager - Most permissions
- Developer - Limited permissions
- Viewer - Read-only access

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

---

## Getting Help

### Documentation
- **Full Guide**: [README.md](README.md)
- **Database Schema**: [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
- **Deployment**: [DEPLOYMENT.md](DEPLOYMENT.md)

### Common Issues

**Can't connect to database?**
- Check `.env` file credentials
- Verify database is running
- Run `python test_tidb_connection.py` (for TiDB)

**Module not found?**
- Activate virtual environment
- Run `pip install -r requirements.txt`

**Migration errors?**
- Try `python manage.py migrate --fake-initial`
- Or reset: `python manage.py migrate rbac_app zero && python manage.py migrate`

---

## What's Next?

1. ✅ Choose your setup (Local or TiDB Cloud)
2. ✅ Follow the quick start guide
3. ✅ Test your connection
4. ✅ Access admin panel
5. ✅ Run example scripts
6. ✅ Start customizing!

---

**Ready to start?**

- **Local Development**: → [QUICKSTART.md](QUICKSTART.md)
- **TiDB Cloud / Remote**: → [TIDB_QUICKSTART.md](TIDB_QUICKSTART.md)
- **Production Deployment**: → [DEPLOYMENT.md](DEPLOYMENT.md)
