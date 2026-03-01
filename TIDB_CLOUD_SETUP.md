# TiDB Cloud Setup Guide

Complete guide to deploy the RBAC Organization Management System on TiDB Cloud.

## What is TiDB Cloud?

TiDB Cloud is a fully-managed, MySQL-compatible distributed database service. It's perfect for scalable applications and works seamlessly with Django ORM.

---

## Step 1: Create TiDB Cloud Account & Cluster

### 1.1 Sign Up for TiDB Cloud

1. Go to https://tidbcloud.com/
2. Click "Sign Up" and create a free account
3. Verify your email address

### 1.2 Create a Serverless Cluster (Free Tier)

1. After login, click **"Create Cluster"**
2. Choose **"Serverless"** (Free tier - perfect for development)
3. Configure:
   - **Cluster Name**: `rbac-cluster` (or your preferred name)
   - **Cloud Provider**: AWS or GCP (choose nearest region)
   - **Region**: Select closest to your location
4. Click **"Create"**
5. Wait 2-3 minutes for cluster creation

### 1.3 Get Connection Details

1. Once cluster is ready, click on your cluster name
2. Click **"Connect"** button
3. Choose connection method: **"Standard Connection"**
4. Note down these details:
   ```
   Host: gateway01.xxxxx.prod.aws.tidbcloud.com
   Port: 4000
   User: xxxxxxxxx.root
   Password: (generate new password or use existing)
   ```
5. **IMPORTANT**: Copy the password - you won't see it again!

### 1.4 Download CA Certificate (Required for SSL)

1. In the Connect dialog, download the **CA certificate**
2. Save it as `ca.pem` in your project root
3. Or download from: https://letsencrypt.org/certs/isrgrootx1.pem

---

## Step 2: Prepare New Machine

### 2.1 Prerequisites

Install these on your new machine:

**Windows:**
```bash
# Python 3.8+
Download from: https://www.python.org/downloads/

# Git (optional, for cloning)
Download from: https://git-scm.com/downloads/
```

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv git

# macOS
brew install python3 git
```

### 2.2 Transfer Project Files

**Option A: Using Git (Recommended)**
```bash
# On current machine - push to GitHub
cd C:\Users\gvenkatesh\rbac_system
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/rbac-system.git
git push -u origin main

# On new machine - clone
git clone https://github.com/yourusername/rbac-system.git
cd rbac-system
```

**Option B: Direct Copy**
```bash
# Zip the project folder
# Copy to new machine via USB/network/cloud storage
# Extract on new machine
```

---

## Step 3: Configure for TiDB Cloud

### 3.1 Update `.env` File

Create or update `.env` with your TiDB connection details:

```env
# TiDB Cloud Connection
DB_NAME=test
DB_USER=xxxxxxxxx.root
DB_PASSWORD=your_tidb_password_here
DB_HOST=gateway01.xxxxx.prod.aws.tidbcloud.com
DB_PORT=4000

# Django Settings
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True

# SSL/TLS Settings
DB_SSL_CA=/path/to/ca.pem
```

**Important Notes:**
- `DB_NAME` is usually `test` for TiDB Serverless (check your cluster details)
- `DB_USER` includes cluster prefix (e.g., `4xPk2a8n3r.root`)
- `DB_HOST` is the gateway hostname (not just the domain)
- `DB_PORT` is typically `4000` for TiDB Cloud

### 3.2 Update Django Settings

The settings are already updated to support TiDB Cloud. Verify `rbac_project/settings.py` has:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME', 'rbac_db'),
        'USER': os.getenv('DB_USER', 'root'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'ssl': {
                'ca': os.getenv('DB_SSL_CA', None),
            } if os.getenv('DB_SSL_CA') else {},
        },
    }
}
```

---

## Step 4: Setup on New Machine

### 4.1 Automated Setup

**Windows:**
```bash
cd rbac_system
setup_tidb.bat
```

**Linux/Mac:**
```bash
cd rbac_system
chmod +x setup_tidb.sh
./setup_tidb.sh
```

### 4.2 Manual Setup

```bash
# Navigate to project
cd rbac_system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Test database connection
python test_tidb_connection.py

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Seed sample data
python manage.py seed_data

# Create superuser (optional)
python manage.py createsuperuser

# Run server
python manage.py runserver 0.0.0.0:8000
```

---

## Step 5: Verify Deployment

### 5.1 Test Database Connection

```bash
python test_tidb_connection.py
```

Expected output:
```
[OK] Connected to TiDB Cloud successfully!
Host: gateway01.xxxxx.prod.aws.tidbcloud.com
Database: test
TiDB Version: X.X.X
```

### 5.2 Access Application

**Local access:**
```
http://localhost:8000/admin/
```

**Network access (if firewall allows):**
```
http://<your-machine-ip>:8000/admin/
```

**Credentials:**
- Username: `admin`
- Password: `password123`

### 5.3 Run Example Script

```bash
python example_usage.py
```

This should show all features working with TiDB Cloud.

---

## TiDB Cloud Specific Considerations

### Database Compatibility

✅ **Fully Compatible:**
- All Django ORM features
- Foreign keys and constraints
- Indexes and transactions
- JSON field support
- Full text search

⚠️ **Differences from MySQL:**
- TiDB uses distributed architecture (better scalability)
- Some admin commands might differ
- Backup/restore handled by TiDB Cloud console

### Performance Tips

1. **Use Connection Pooling** (for production):
   ```python
   # In settings.py
   DATABASES['default']['CONN_MAX_AGE'] = 600
   ```

2. **Enable Query Caching**:
   ```python
   CACHES = {
       'default': {
           'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
           'LOCATION': 'cache_table',
       }
   }
   ```

3. **Monitor Performance**:
   - Use TiDB Cloud dashboard
   - Check slow query logs
   - Monitor connection usage

---

## Deployment Checklist

- [ ] TiDB Cloud cluster created
- [ ] Connection credentials obtained
- [ ] CA certificate downloaded
- [ ] `.env` file configured
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Database connection tested
- [ ] Migrations run successfully
- [ ] Sample data seeded
- [ ] Admin interface accessible
- [ ] Example script runs without errors

---

## Security Best Practices

### 1. Environment Variables
Never commit `.env` to version control:
```bash
# Add to .gitignore
.env
ca.pem
*.pem
```

### 2. SSL/TLS Encryption
Always use SSL for TiDB Cloud connections:
```python
# Verify DB_SSL_CA is set in .env
DB_SSL_CA=/path/to/ca.pem
```

### 3. Strong Passwords
- Use strong SECRET_KEY in production
- Change default admin password
- Rotate TiDB Cloud password regularly

### 4. Firewall Rules
Configure TiDB Cloud IP whitelist:
- Go to cluster settings
- Add allowed IP addresses
- Use VPN for additional security

### 5. Production Settings
Update settings for production:
```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', 'your-ip-address']
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

---

## Troubleshooting

### Connection Errors

**Error: `Access denied for user`**
- Verify username includes cluster prefix (e.g., `4xPk2a8n3r.root`)
- Check password is correct
- Ensure user has necessary privileges

**Error: `SSL connection error`**
- Download CA certificate
- Set `DB_SSL_CA` in `.env`
- Verify certificate path is correct

**Error: `Can't connect to server`**
- Check firewall settings
- Verify hostname and port
- Check TiDB Cloud cluster status
- Add your IP to whitelist in TiDB console

### Migration Errors

**Error: `Table already exists`**
```bash
python manage.py migrate --fake-initial
```

**Error: `No such table`**
```bash
python manage.py migrate
```

### Performance Issues

**Slow queries:**
- Check TiDB Cloud dashboard
- Add indexes where needed
- Use select_related() and prefetch_related()

**Connection timeout:**
- Increase `CONN_MAX_AGE` in settings
- Check network latency
- Consider regional deployment closer to TiDB cluster

---

## Monitoring & Maintenance

### TiDB Cloud Dashboard

Monitor:
- Query performance
- Connection count
- Storage usage
- CPU/Memory usage

### Django Logging

Add to settings.py:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': 'debug.log',
        },
    },
    'loggers': {
        'django.db.backends': {
            'handlers': ['file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
```

### Backup Strategy

**Automatic Backups:**
- TiDB Cloud handles automatic backups
- Check retention policy in console
- Default: 7 days retention

**Manual Backup:**
```bash
# Export data
python manage.py dumpdata > backup.json

# Restore data
python manage.py loaddata backup.json
```

---

## Scaling Considerations

### Horizontal Scaling
- TiDB automatically handles horizontal scaling
- Add more nodes via TiDB Cloud console
- No application code changes needed

### Vertical Scaling
- Upgrade cluster tier in TiDB console
- Serverless → Dedicated for production
- Zero downtime scaling

### Connection Pooling
```python
# Install
pip install django-db-connection-pool

# In settings.py
DATABASES['default']['ENGINE'] = 'dj_db_conn_pool.backends.mysql'
DATABASES['default']['POOL_OPTIONS'] = {
    'POOL_SIZE': 10,
    'MAX_OVERFLOW': 10,
}
```

---

## Cost Optimization

### Free Tier Limits (Serverless)
- 5 GB storage
- Shared compute resources
- Perfect for development/testing

### Paid Tier (When Needed)
- Dedicated clusters
- Guaranteed resources
- Production workloads

### Tips to Minimize Costs
1. Use Serverless for dev/test
2. Monitor query performance
3. Optimize database queries
4. Use appropriate indexes
5. Clean up unused data

---

## Support & Resources

### Official Documentation
- TiDB Cloud Docs: https://docs.pingcap.com/tidbcloud/
- Django + TiDB: https://docs.pingcap.com/tidb/stable/dev-guide-sample-application-python-django

### Community
- TiDB Community: https://ask.pingcap.com/
- Django Forum: https://forum.djangoproject.com/

### Getting Help
- TiDB Cloud Support: support@pingcap.com
- Check cluster status: https://status.tidbcloud.com/

---

## Next Steps

After successful deployment:

1. **Customize the System**
   - Add your own models
   - Customize permissions
   - Build custom views

2. **Deploy to Production**
   - Use Dedicated TiDB cluster
   - Deploy Django with Gunicorn/uWSGI
   - Add Nginx reverse proxy
   - Use proper domain with SSL

3. **Add Monitoring**
   - Setup application monitoring (Sentry, New Relic)
   - Configure log aggregation
   - Setup alerts for errors

4. **Performance Tuning**
   - Optimize queries
   - Add caching layer (Redis)
   - Configure CDN for static files

---

**Ready to deploy?** Follow the steps above and your RBAC system will be running on TiDB Cloud in minutes!
