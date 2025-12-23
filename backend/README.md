# TechEdu Student Support System - Backend API

FastAPI-based backend for the TechEdu Student Support System.

## Prerequisites

- Python 3.9 or higher
- MySQL 8.0 or higher **REQUIRED**
- pip (Python package manager)

## Setup Instructions

### 1. MySQL Database Setup (Required First)

Before setting up the backend, you **must** have MySQL installed and running:

#### Install MySQL

- **macOS**: `brew install mysql` then `brew services start mysql`
- **Linux**: `sudo apt-get install mysql-server` then `sudo systemctl start mysql`
- **Windows**: [Download MySQL Installer](https://dev.mysql.com/downloads/installer/)

#### Verify MySQL is Running

```bash
mysql --version
mysql -u root -p
```

The database will be automatically created when you first run the application.

### 2. Python Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your MySQL credentials
# Required variables:
# MYSQL_HOST=localhost
# MYSQL_PORT=3306
# MYSQL_USER=root
# MYSQL_PASSWORD=your_mysql_password_here
# MYSQL_DATABASE=uniassist
```

### 4. Generate Test Data (Optional)

```bash
# Generate realistic dummy data for 15,000 students
python generate_dummy_data.py
```

This will populate the database with test students, courses, financial aid, and housing data.

### 5. Run the Application

```bash
# Start the FastAPI server
python -m app.main
```

The server will start on http://localhost:8000

## API Documentation

Once the server is running, visit:

- **Interactive API Docs (Swagger)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

## Default Credentials

After running the application, you can log in with:

- **Email**: sarah.johnson@techedu.edu
- **Password**: demo123

## Dependencies

All required packages are in `requirements.txt`:

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **sqlalchemy** - Database ORM
- **pymysql** - MySQL driver
- **python-jose** - JWT token handling
- **passlib** - Password hashing
- **pydantic** - Data validation
- **email-validator** - Email validation

## Troubleshooting

### MySQL Connection Error

**Error**: `Can't connect to MySQL server`

**Solutions**:
1. Check MySQL is running: `brew services list | grep mysql` (macOS)
2. Verify credentials: `mysql -u root -p`
3. Check port 3306: `lsof -i :3306`
4. Update `.env` with correct password

### Import Errors

**Error**: `ModuleNotFoundError`

**Solution**: Ensure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Port Already in Use

**Error**: `Address already in use`

**Solution**: Another process is using port 8000:
```bash
# Find the process
lsof -i :8000

# Kill it (macOS/Linux)
kill -9 <PID>
```