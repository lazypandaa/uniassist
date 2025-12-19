# UniAssist Pro - API Documentation

## Authentication

### POST /token
Get authentication token

**Request:**
```json
{
  "username": "sarah.johnson@techedu.edu",
  "password": "demo123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJh...",
  "token_type": "bearer"
}
```

## Chat Endpoints

### POST /api/chat
Send message to AI assistant

**Headers:**
```
Authorization: Bearer {token}
```

**Request:**
```json
{
  "student_id": "STU2024001",
  "message": "What is my GPA?",
  "history": []
}
```

**Response:**
```json
{
  "text": "Your current GPA is 3.7",
  "category": "grades",
  "confidence": 0.92,
  "automated": true,
  "timestamp": "2025-12-19T10:30:00",
  "sources": ["grades.techedu.edu"]
}
```

## Student Endpoints

### GET /api/students/{student_id}
Get student profile

### GET /api/analytics
Get system metrics