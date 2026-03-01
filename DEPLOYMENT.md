# Deployment Guide

This guide explains how to deploy the RBAC Organization Management System on different environments.

## Quick Links

- **Local MySQL Setup**: See [QUICKSTART.md](QUICKSTART.md)
- **TiDB Cloud Setup**: See [TIDB_QUICKSTART.md](TIDB_QUICKSTART.md)
- **Full Documentation**: See [README.md](README.md)
- **Database Schema**: See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

---

## Deployment Options

### Option 1: Local MySQL (Development)

**Best for:** Local development and testing

**Requirements:**
- MySQL 8.0+ installed locally
- Python 3.8+
- 5 minutes setup time

**Quick Setup:**
```bash
# Windows
setup.bat

# Linux/Mac
chmod +x setup.sh && ./setup.sh
```

**Pros:**
- Fast local development
- No internet dependency
- Full control

**Cons:**
- Not scalable
- Single machine only
- Manual backups

---

### Option 2: TiDB Cloud (Production/Remote)

**Best for:** Production deployment, remote access, scalability

**Requirements:**
- TiDB Cloud account (free tier available)
- Internet connection
- Python 3.8+
- 10 minutes setup time

**Quick Setup:**
```bash
# Windows
setup_tidb.bat

# Linux/Mac
chmod +x setup_tidb.sh && ./setup_tidb.sh
```

**Pros:**
- Cloud-hosted (accessible anywhere)
- Auto-scaling
- Automatic backups
- High availability
- MySQL compatible

**Cons:**
- Requires internet
- Free tier has limits
- Minimal latency (cloud-hosted)

---

## Deployment Comparison

| Feature | Local MySQL | TiDB Cloud |
|---------|-------------|------------|
| **Setup Time** | 5 minutes | 10 minutes |
| **Cost** | Free | Free tier available |
| **Scalability** | Limited | Auto-scaling |
| **Remote Access** | No | Yes |
| **Backups** | Manual | Automatic |
| **HA/Failover** | No | Yes |
| **SSL/TLS** | Optional | Required |
| **Best For** | Development | Production |

---

## Step-by-Step: Local MySQL

### 1. Install MySQL

**Windows:**
- Download from https://dev.mysql.com/downloads/installer/
- Run installer and note root password

**Linux:**
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

**Mac:**
```bash
brew install mysql
brew services start mysql
```

### 2. Clone/Copy Project

```bash
# Copy project files to machine
cd /path/to/rbac_system
```

### 3. Configure Environment

Edit `.env`:
```env
DB_NAME=rbac_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
```

### 4. Run Setup

```bash
# Windows
setup.bat

# Linux/Mac
./setup.sh
```

### 5. Access Application

```
http://localhost:8000/admin/
Username: admin
Password: password123
```

---

## Step-by-Step: TiDB Cloud

### 1. Create TiDB Account

1. Go to https://tidbcloud.com/
2. Sign up (free)
3. Verify email

### 2. Create Cluster

1. Click "Create Cluster"
2. Choose "Serverless" (free tier)
3. Name: `rbac-cluster`
4. Wait 2-3 minutes

### 3. Get Credentials

Click "Connect" and note:
- Host
- Port (usually 4000)
- User (includes cluster prefix)
- Password (generate and save)

### 4. Download SSL Certificate

```bash
# Windows PowerShell
Invoke-WebRequest -Uri "https://letsencrypt.org/certs/isrgrootx1.pem" -OutFile "ca.pem"

# Linux/Mac
wget https://letsencrypt.org/certs/isrgrootx1.pem -O ca.pem
```

### 5. Copy Project to New Machine

Transfer project files to target machine.

### 6. Configure Environment

Edit `.env`:
```env
DB_NAME=test
DB_USER=4xPk2a8n3r.root
DB_PASSWORD=your_tidb_password
DB_HOST=gateway01.xxxxx.prod.aws.tidbcloud.com
DB_PORT=4000
DB_SSL_CA=ca.pem
```

### 7. Run Setup

```bash
# Windows
setup_tidb.bat

# Linux/Mac
./setup_tidb.sh
```

### 8. Access Application

```
http://localhost:8000/admin/
Username: admin
Password: password123
```

---

## Production Deployment Checklist

### Security

- [ ] Change `SECRET_KEY` in `.env`
- [ ] Set `DEBUG=False` in `.env`
- [ ] Update `ALLOWED_HOSTS` in settings.py
- [ ] Change admin password
- [ ] Enable HTTPS
- [ ] Setup firewall rules
- [ ] Use strong database passwords
- [ ] Rotate credentials regularly

### Performance

- [ ] Enable connection pooling
- [ ] Setup caching (Redis)
- [ ] Configure CDN for static files
- [ ] Optimize database indexes
- [ ] Enable query caching
- [ ] Setup monitoring

### Reliability

- [ ] Configure automatic backups
- [ ] Setup error tracking (Sentry)
- [ ] Configure logging
- [ ] Setup health checks
- [ ] Document recovery procedures
- [ ] Test backup/restore

### Scalability

- [ ] Use production WSGI server (Gunicorn/uWSGI)
- [ ] Setup reverse proxy (Nginx)
- [ ] Configure load balancing (if needed)
- [ ] Monitor resource usage
- [ ] Plan scaling strategy

---

## Web Server Deployment

### Using Gunicorn (Linux/Mac)

```bash
# Install Gunicorn
pip install gunicorn

# Run application
gunicorn rbac_project.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --timeout 60
```

### Using uWSGI (Linux)

```bash
# Install uWSGI
pip install uwsgi

# Run application
uwsgi --http :8000 \
    --module rbac_project.wsgi:application \
    --master \
    --processes 4 \
    --threads 2
```

### Using IIS (Windows)

1. Install Python
2. Install wfastcgi: `pip install wfastcgi`
3. Enable wfastcgi: `wfastcgi-enable`
4. Configure IIS website
5. Add web.config

---

## Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/rbac_system/static/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Docker Deployment (Optional)

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "rbac_project.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DB_HOST=host.docker.internal
    env_file:
      - .env
    depends_on:
      - db

  db:
    image: mysql:8.0
    environment:
      MYSQL_DATABASE: rbac_db
      MYSQL_ROOT_PASSWORD: password
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  mysql_data:
```

### Run with Docker

```bash
# Build and run
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Seed data
docker-compose exec web python manage.py seed_data
```

---

## Environment Variables Reference

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| DB_NAME | Database name | `rbac_db` or `test` |
| DB_USER | Database user | `root` or `cluster.root` |
| DB_PASSWORD | Database password | `your_password` |
| DB_HOST | Database host | `localhost` or TiDB host |
| DB_PORT | Database port | `3306` or `4000` |
| SECRET_KEY | Django secret key | Long random string |

### Optional

| Variable | Description | Example |
|----------|-------------|---------|
| DB_SSL_CA | SSL certificate path | `ca.pem` (required for TiDB) |
| DEBUG | Debug mode | `True` or `False` |
| ALLOWED_HOSTS | Allowed hostnames | `localhost,your-domain.com` |

---

## Monitoring & Logs

### Application Logs

```python
# In settings.py
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
        },
    },
}
```

### Database Monitoring

**Local MySQL:**
```sql
-- Check connections
SHOW PROCESSLIST;

-- Check slow queries
SHOW VARIABLES LIKE 'slow_query%';
```

**TiDB Cloud:**
- Use TiDB Cloud dashboard
- Monitor query performance
- Check cluster metrics
- Review slow query logs

---

## Backup & Restore

### Local MySQL

**Backup:**
```bash
mysqldump -u root -p rbac_db > backup.sql
```

**Restore:**
```bash
mysql -u root -p rbac_db < backup.sql
```

### TiDB Cloud

**Backup:**
- Automatic backups via console
- Manual snapshots available
- Point-in-time recovery

**Restore:**
- Use TiDB Cloud console
- Select backup to restore
- Create new cluster from backup

### Django Data Export

**Export:**
```bash
python manage.py dumpdata > data.json
python manage.py dumpdata rbac_app > rbac_data.json
```

**Import:**
```bash
python manage.py loaddata data.json
```

---

## Troubleshooting

### Connection Issues

**Problem:** Can't connect to database

**Solutions:**
1. Check `.env` credentials
2. Verify database is running
3. Test with connection script: `python test_tidb_connection.py`
4. Check firewall/security groups
5. Verify SSL certificate (TiDB)

### Migration Errors

**Problem:** Migration fails

**Solutions:**
```bash
# Reset migrations
python manage.py migrate rbac_app zero
python manage.py migrate

# Or fake initial
python manage.py migrate --fake-initial
```

### Import Errors

**Problem:** Module not found

**Solutions:**
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate      # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

---

## Support & Documentation

- **Quick Start (Local)**: [QUICKSTART.md](QUICKSTART.md)
- **Quick Start (TiDB)**: [TIDB_QUICKSTART.md](TIDB_QUICKSTART.md)
- **Full Setup Guide**: [README.md](README.md)
- **TiDB Cloud Guide**: [TIDB_CLOUD_SETUP.md](TIDB_CLOUD_SETUP.md)
- **Database Schema**: [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

---

**Ready to deploy?** Choose your deployment option and follow the steps above!
