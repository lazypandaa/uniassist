# Quick Setup Guide for TechEdu Student Support System

This guide will help you set up and run the project from scratch.

## ⚠️ Critical Requirements

Before starting, you **MUST** have these installed:

1. **Python 3.9+**
2. **Node.js 16+**
3. **MySQL 8.0+** ⚠️ **REQUIRED - The app will not work without MySQL**

## Step-by-Step Setup

### Step 1: Verify Prerequisites

```bash
# Check Python version (should be 3.9 or higher)
python --version

# Check Node.js version (should be 16 or higher)
node --version

# Check MySQL is installed and running
mysql --version
mysql -u root -p
```

If any of these fail, install the missing software first.

### Step 2: Start MySQL

**macOS:**
```bash
brew services start mysql
# or
mysql.server start
```

**Linux:**
```bash
sudo systemctl start mysql
```

**Windows:**
- Start MySQL from Services application

### Step 3: Clone & Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env

# Edit .env file with your MySQL password
# nano .env  # or use any text editor
# Update MYSQL_PASSWORD to your MySQL root password

# (Optional) Generate test data
python generate_dummy_data.py

# Start backend server
python -m app.main
```

✅ Backend should now be running at http://localhost:8000

### Step 4: Setup Frontend (New Terminal)

Open a **new terminal window/tab**:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

✅ Frontend should open automatically at http://localhost:3000

### Step 5: Login

Use these credentials:
- **Email**: sarah.johnson@techedu.edu
- **Password**: demo123

## Common Issues & Solutions

### ❌ "Can't connect to MySQL server"

**Problem**: MySQL is not running or credentials are wrong

**Solution**:
```bash
# Check if MySQL is running
brew services list | grep mysql  # macOS
sudo systemctl status mysql      # Linux

# Start MySQL if not running
brew services start mysql        # macOS
sudo systemctl start mysql       # Linux

# Verify you can login
mysql -u root -p

# Update .env file with correct password
```

### ❌ "ModuleNotFoundError" in Python

**Problem**: Dependencies not installed or wrong virtual environment

**Solution**:
```bash
# Make sure you're in the backend directory
cd backend

# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### ❌ "Module not found" in React

**Problem**: npm dependencies not installed

**Solution**:
```bash
# Make sure you're in the frontend directory
cd frontend

# Clear and reinstall
rm -rf node_modules package-lock.json
npm install
```

### ❌ Port 8000 or 3000 already in use

**Solution**:
```bash
# Find process using the port
lsof -i :8000  # or :3000

# Kill the process
kill -9 <PID>
```

### ❌ "Database 'uniassist' doesn't exist"

**Problem**: Database wasn't auto-created

**Solution**:
```bash
# Login to MySQL
mysql -u root -p

# Create database manually
CREATE DATABASE uniassist;
exit;

# Restart backend
python -m app.main
```

## Verification Checklist

After setup, verify everything works:

- [ ] MySQL is running: `mysql --version` works
- [ ] Backend is running: http://localhost:8000/docs shows API docs
- [ ] Frontend is running: http://localhost:3000 shows login page
- [ ] Can login with demo credentials
- [ ] Can send messages in chat interface
- [ ] No errors in terminal windows

## Project Structure

```
uniassist-pro/
├── backend/
│   ├── app/              # Application code
│   ├── requirements.txt  # Python dependencies
│   ├── .env             # Your MySQL credentials (create from .env.example)
│   └── venv/            # Virtual environment (created during setup)
├── frontend/
│   ├── src/             # React source code
│   ├── package.json     # Node dependencies
│   └── node_modules/    # Installed packages (created during npm install)
└── database/            # SQL schemas
```

## Next Steps

1. Explore the application at http://localhost:3000
2. Check API documentation at http://localhost:8000/docs
3. Try different queries to test the AI assistant
4. Generate more test data with `python generate_dummy_data.py`

## Need Help?

If you encounter issues not covered here:

1. Check the detailed README.md in the root directory
2. Check backend/README.md for backend-specific issues
3. Check frontend/README.md for frontend-specific issues
4. Ensure all prerequisites are properly installed
5. Make sure MySQL is running and accessible

## Quick Command Reference

**Start Backend:**
```bash
cd backend
source venv/bin/activate
python -m app.main
```

**Start Frontend:**
```bash
cd frontend
npm start
```

**Check MySQL:**
```bash
mysql -u root -p
SHOW DATABASES;
USE uniassist;
SHOW TABLES;
```

**Generate Data:**
```bash
cd backend
source venv/bin/activate
python generate_dummy_data.py
```
