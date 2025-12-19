# UniAssist Pro - System Architecture

## Overview

```
┌─────────────┐
│   Frontend  │ (React)
│  Port 3000  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ API Gateway │ (FastAPI)
│  Port 8000  │
└──────┬──────┘
       │
       ├─────────► AI Service (GPT-4 Integration)
       │
       ├─────────► Data Service (Unified Student Data)
       │
       ├─────────► Analytics Service
       │
       ▼
┌─────────────┐
│  Database   │ (PostgreSQL)
│  Port 5432  │
└─────────────┘
```

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database
- **Redis**: Caching layer
- **JWT**: Authentication
- **OpenAI GPT-4**: AI responses

### Frontend
- **React 18**: UI framework
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **Lucide React**: Icons

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **GitHub Actions**: CI/CD