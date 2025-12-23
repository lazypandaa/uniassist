#!/bin/bash

# TechEdu Student Support System - Setup Verification Script
# This script checks if your system is ready to run the application

echo "======================================"
echo "TechEdu Setup Verification"
echo "======================================"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0

# Check Python
echo "Checking Python..."
if command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
        echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION (OK)"
    else
        echo -e "${RED}✗${NC} Python $PYTHON_VERSION (Need 3.9+)"
        ERRORS=$((ERRORS+1))
    fi
else
    echo -e "${RED}✗${NC} Python not found"
    echo "  Install from: https://www.python.org/downloads/"
    ERRORS=$((ERRORS+1))
fi
echo ""

# Check Node.js
echo "Checking Node.js..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version | sed 's/v//')
    NODE_MAJOR=$(echo $NODE_VERSION | cut -d. -f1)
    
    if [ "$NODE_MAJOR" -ge 16 ]; then
        echo -e "${GREEN}✓${NC} Node.js $NODE_VERSION (OK)"
    else
        echo -e "${RED}✗${NC} Node.js $NODE_VERSION (Need 16+)"
        ERRORS=$((ERRORS+1))
    fi
else
    echo -e "${RED}✗${NC} Node.js not found"
    echo "  Install from: https://nodejs.org/"
    ERRORS=$((ERRORS+1))
fi
echo ""

# Check npm
echo "Checking npm..."
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✓${NC} npm $NPM_VERSION (OK)"
else
    echo -e "${RED}✗${NC} npm not found (comes with Node.js)"
    ERRORS=$((ERRORS+1))
fi
echo ""

# Check MySQL
echo "Checking MySQL..."
if command -v mysql &> /dev/null; then
    MYSQL_VERSION=$(mysql --version | awk '{print $5}' | sed 's/,//')
    echo -e "${GREEN}✓${NC} MySQL $MYSQL_VERSION (Installed)"
    
    # Try to connect to MySQL
    echo "Checking MySQL connection..."
    if mysql -u root -p --execute="SELECT 1;" &> /dev/null; then
        echo -e "${GREEN}✓${NC} MySQL is running and accessible"
    else
        echo -e "${YELLOW}⚠${NC} MySQL installed but connection failed"
        echo "  Try: mysql -u root -p"
        echo "  Or start MySQL service:"
        echo "    macOS: brew services start mysql"
        echo "    Linux: sudo systemctl start mysql"
    fi
else
    echo -e "${RED}✗${NC} MySQL not found - REQUIRED!"
    echo "  Install from: https://dev.mysql.com/downloads/mysql/"
    echo "  macOS: brew install mysql"
    echo "  Linux: sudo apt-get install mysql-server"
    ERRORS=$((ERRORS+1))
fi
echo ""

# Check if in correct directory
echo "Checking project structure..."
if [ -d "backend" ] && [ -d "frontend" ]; then
    echo -e "${GREEN}✓${NC} In correct project directory"
else
    echo -e "${RED}✗${NC} Not in project root directory"
    echo "  Run this script from: uniassist-pro/"
    ERRORS=$((ERRORS+1))
fi
echo ""

# Check backend files
echo "Checking backend setup..."
if [ -f "backend/requirements.txt" ]; then
    echo -e "${GREEN}✓${NC} requirements.txt exists"
else
    echo -e "${RED}✗${NC} requirements.txt not found"
    ERRORS=$((ERRORS+1))
fi

if [ -f "backend/.env.example" ]; then
    echo -e "${GREEN}✓${NC} .env.example exists"
else
    echo -e "${RED}✗${NC} .env.example not found"
    ERRORS=$((ERRORS+1))
fi

if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✓${NC} .env file exists"
else
    echo -e "${YELLOW}⚠${NC} .env file not created yet"
    echo "  Run: cp backend/.env.example backend/.env"
fi

if [ -d "backend/venv" ]; then
    echo -e "${GREEN}✓${NC} Virtual environment exists"
else
    echo -e "${YELLOW}⚠${NC} Virtual environment not created yet"
    echo "  Run: cd backend && python -m venv venv"
fi
echo ""

# Check frontend files
echo "Checking frontend setup..."
if [ -f "frontend/package.json" ]; then
    echo -e "${GREEN}✓${NC} package.json exists"
else
    echo -e "${RED}✗${NC} package.json not found"
    ERRORS=$((ERRORS+1))
fi

if [ -d "frontend/node_modules" ]; then
    echo -e "${GREEN}✓${NC} Node modules installed"
else
    echo -e "${YELLOW}⚠${NC} Node modules not installed yet"
    echo "  Run: cd frontend && npm install"
fi
echo ""

# Check ports
echo "Checking ports..."
if lsof -i :3306 &> /dev/null; then
    echo -e "${GREEN}✓${NC} Port 3306 (MySQL) in use"
else
    echo -e "${YELLOW}⚠${NC} Port 3306 (MySQL) not in use"
    echo "  MySQL may not be running"
fi

if lsof -i :8000 &> /dev/null; then
    echo -e "${YELLOW}⚠${NC} Port 8000 (Backend) already in use"
    echo "  Kill process or backend is already running"
else
    echo -e "${GREEN}✓${NC} Port 8000 (Backend) available"
fi

if lsof -i :3000 &> /dev/null; then
    echo -e "${YELLOW}⚠${NC} Port 3000 (Frontend) already in use"
    echo "  Kill process or frontend is already running"
else
    echo -e "${GREEN}✓${NC} Port 3000 (Frontend) available"
fi
echo ""

# Final verdict
echo "======================================"
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ All critical requirements met!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Create .env file: cp backend/.env.example backend/.env"
    echo "2. Edit .env with your MySQL password"
    echo "3. Setup backend: cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    echo "4. Run backend: python -m app.main"
    echo "5. In new terminal, setup frontend: cd frontend && npm install && npm start"
    echo ""
    echo "See SETUP_GUIDE.md for detailed instructions"
else
    echo -e "${RED}✗ $ERRORS critical requirement(s) missing${NC}"
    echo ""
    echo "Please install missing requirements before proceeding."
    echo "See README.md for installation instructions."
fi
echo "======================================"
