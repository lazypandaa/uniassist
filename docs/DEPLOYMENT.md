# UniAssist Pro - Deployment Guide

## Local Development

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Docker Deployment

```bash
docker-compose up --build
```

## Production Deployment

### AWS Deployment
1. Set up EC2 instances
2. Configure RDS for PostgreSQL
3. Set up Application Load Balancer
4. Configure Auto Scaling

### Environment Variables
See `.env.example` for required configuration.