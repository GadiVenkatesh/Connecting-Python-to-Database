# TiDB Cloud Quick Start

Get your RBAC system running on TiDB Cloud in 10 minutes!

## Prerequisites

- Python 3.8+
- Internet connection
- Text editor

## Part 1: TiDB Cloud Setup (3 minutes)

### 1. Create TiDB Cloud Account

1. Go to https://tidbcloud.com/
2. Click **"Sign Up"** (free account)
3. Verify your email

### 2. Create Cluster

1. Click **"Create Cluster"**
2. Select **"Serverless"** (Free tier)
3. Name it: `rbac-cluster`
4. Choose closest region
5. Click **"Create"** and wait 2-3 minutes

### 3. Get Connection Info

1. Click **"Connect"** button
2. Choose **"Standard Connection"**
3. Copy these details:

```
Host: gateway01.xxxxx.prod.aws.tidbcloud.com
Port: 4000
User: 4xPk2a8n3r.root
Password: (click "Generate Password" and SAVE IT!)
Database: test
```

### 4. Download CA Certificate

```bash
# Windows (PowerShell)
Invoke-WebRequest -Uri "https://letsencrypt.org/certs/isrgrootx1.pem" -OutFile "ca.pem"

# Linux/Mac
wget https://letsencrypt.org/certs/isrgrootx1.pem -O ca.pem

# Or download manually and save as ca.pem
```

## Part 2: Setup on New Machine (7 minutes)

### Option A: Automated Setup (Recommended)

#### Windows:
```bash
# 1. Copy project to new machine
# 2. Open Command Prompt in project folder
cd path\to\rbac_system

# 3. Run setup
setup_tidb.bat

# 4. When prompted, edit .env with your TiDB credentials
# 5. Press any key to continue
```

#### Linux/Mac:
```bash
# 1. Copy project to new machine
# 2. Open Terminal in project folder
cd path/to/rbac_system

# 3. Make script executable and run
chmod +x setup_tidb.sh
./setup_tidb.sh

# 4. When prompted, edit .env with your TiDB credentials
# 5. Press Enter to continue
```

### Option B: Manual Setup

#### Step 1: Configure Environment

Edit `.env` file with your TiDB credentials:

```env
DB_NAME=test
DB_USER=4xPk2a8n3r.root
DB_PASSWORD=YOUR_PASSWORD_HERE
DB_HOST=gateway01.xxxxx.prod.aws.tidbcloud.com
DB_PORT=4000
DB_SSL_CA=ca.pem

SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
```

#### Step 2: Install and Run

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Test connection
python test_tidb_connection.py

# Run migrations
python manage.py migrate

# Seed data
python manage.py seed_data

# Start server
python manage.py runserver
```

## Part 3: Verify (1 minute)

### Test Connection

```bash
python test_tidb_connection.py
```

Expected output:
```
[OK] Connection successful!
Database: test
Version: X.X.X-TiDB-vX.X.X
```

### Access Admin

1. Open browser: http://localhost:8000/admin/
2. Login:
   - Username: `admin`
   - Password: `password123`

### Run Examples

```bash
python example_usage.py
```

## Common Issues & Solutions

### Issue 1: Connection Failed

**Error:** `Access denied for user`

**Solution:**
- Verify username includes cluster prefix (e.g., `4xPk2a8n3r.root`)
- Check password is correct
- Ensure `.env` file is in project root

### Issue 2: SSL Error

**Error:** `SSL connection error`

**Solution:**
```bash
# Download CA certificate
wget https://letsencrypt.org/certs/isrgrootx1.pem -O ca.pem

# Update .env
DB_SSL_CA=ca.pem
```

### Issue 3: Can't Connect

**Error:** `Can't connect to MySQL server`

**Solution:**
1. Check cluster status in TiDB console
2. Add your IP to whitelist:
   - Go to TiDB console
   - Click cluster → Security
   - Add your IP address
3. Verify firewall allows outbound port 4000

### Issue 4: Python Module Error

**Error:** `No module named 'MySQLdb'`

**Solution:**
```bash
# Ensure virtual environment is activated
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Quick Reference

### Important Commands

```bash
# Test connection
python test_tidb_connection.py

# Run migrations
python manage.py migrate

# Seed data
python manage.py seed_data

# Create superuser
python manage.py createsuperuser

# Start server
python manage.py runserver

# Run examples
python example_usage.py
```

### Default Credentials

**Admin Panel:**
- URL: http://localhost:8000/admin/
- Username: `admin`
- Password: `password123`

### Project Structure

```
rbac_system/
├── .env                    ← TiDB credentials here
├── ca.pem                  ← SSL certificate
├── requirements.txt        ← Dependencies
├── test_tidb_connection.py ← Test script
├── setup_tidb.bat/.sh      ← Setup scripts
└── manage.py               ← Django management
```

## Next Steps

After successful setup:

1. **Customize the System**
   - Add your own models
   - Modify permissions
   - Create custom views

2. **Secure for Production**
   - Change `SECRET_KEY` in `.env`
   - Set `DEBUG=False`
   - Update `ALLOWED_HOSTS`
   - Use strong admin password

3. **Scale Your Application**
   - TiDB Cloud handles scaling automatically
   - Add more resources via console
   - Setup monitoring and alerts

## Support

- **Full Documentation:** See `TIDB_CLOUD_SETUP.md`
- **TiDB Docs:** https://docs.pingcap.com/tidbcloud/
- **TiDB Community:** https://ask.pingcap.com/
- **Django Docs:** https://docs.djangoproject.com/

## Summary Checklist

- [ ] TiDB Cloud account created
- [ ] Serverless cluster created
- [ ] Connection credentials saved
- [ ] CA certificate downloaded
- [ ] `.env` file configured
- [ ] Connection test passed
- [ ] Migrations completed
- [ ] Sample data seeded
- [ ] Admin panel accessible
- [ ] Example script runs successfully

**All done?** Your RBAC system is now running on TiDB Cloud! 🎉

---

**Need help?** Check `TIDB_CLOUD_SETUP.md` for detailed documentation.
