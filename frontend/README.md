# TechEdu Student Support System - Frontend

React-based frontend for the TechEdu Student Support System.

## Prerequisites

- Node.js 16 or higher
- npm (comes with Node.js)
- Backend server running on http://localhost:8000

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

This will install all required packages including:
- React 18
- Axios (for API calls)
- Lucide React (for icons)
- Tailwind CSS (for styling)

### 2. Start Development Server

```bash
npm start
```

The application will automatically open in your browser at http://localhost:3000

## Available Scripts

- **`npm start`** - Runs the app in development mode
- **`npm run build`** - Builds the app for production
- **`npm test`** - Launches the test runner

## Features

- Chat interface with AI assistant
- Student profile view
- Analytics dashboard (admin only)
- Real-time query tracking
- Mobile responsive design
- Secure authentication (JWT)

## Demo Credentials

- **Student Account**:
  - Email: sarah.johnson@techedu.edu
  - Password: demo123

## Troubleshooting

### Port Already in Use

If port 3000 is already in use:

```bash
# Kill the process
lsof -i :3000
kill -9 <PID>

# Or run on different port
PORT=3001 npm start
```

### Cannot Connect to Backend

Ensure backend is running at http://localhost:8000/docs

### Module Not Found

```bash
rm -rf node_modules package-lock.json
npm install
```