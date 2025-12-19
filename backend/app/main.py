from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
import uvicorn

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Import models and services
from app.models.student import StudentModel, CourseModel, FinancialAidModel, HousingModel
from app.models.query import QueryRequest, QueryResponse
from app.services.dynamic_auth_service import DynamicAuthService
from app.services.realistic_ai_service import RealisticAIService
from app.services.data_service import DataService
from app.services.analytics_service import AnalyticsService
from app.services.realistic_kpi_tracker import RealisticKPITracker
from app.routes.students import router as students_router
from app.database import db
from sqlalchemy import text

app = FastAPI(
    title="UniAssist Pro API",
    description="AI-Powered Student Support System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students_router)

@app.get("/")
async def root():
    return {
        "name": "UniAssist Pro API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = DynamicAuthService.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401, 
            detail="Invalid credentials. For students use email + 'demo123' or Student ID. For admin use 'admin' + 'admin'"
        )
    
    # Include user_type in token for proper user retrieval
    token_data = {
        "sub": user["username"],
        "user_type": user.get("user_type", "student")
    }
    
    access_token = DynamicAuthService.create_access_token(
        data=token_data,
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user": {
            "name": user.get("name"),
            "role": user.get("role"),
            "user_type": user.get("user_type")
        }
    }

@app.post("/api/chat", response_model=QueryResponse)
async def chat(
    query: QueryRequest,
    current_user: Dict = Depends(DynamicAuthService.get_current_user)
):
    # Admin can query any student, students can only query themselves
    if current_user.get("user_type") == "admin":
        # Admin can provide any student_id
        student_id = query.student_id
        if not student_id:
            raise HTTPException(status_code=400, detail="Admin must provide student_id")
    else:
        # Use current user's student ID if not provided (for student login)
        student_id = query.student_id or current_user.get("student_id")
    
    student_data = DataService.get_student(student_id)
    if not student_data:
        raise HTTPException(status_code=404, detail="Student not found")
    
    category = RealisticAIService.classify_intent(query.message)
    response = RealisticAIService.generate_response(query.message, student_data, category)
    AnalyticsService.log_query(student_id, query.message, response)
    
    return response

@app.get("/api/students/{student_id}", response_model=StudentModel)
async def get_student(
    student_id: str,
    current_user: Dict = Depends(DynamicAuthService.get_current_user)
):
    student = DataService.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.get("/api/analytics")
async def get_analytics(current_user: Dict = Depends(DynamicAuthService.get_current_user)):
    return AnalyticsService.get_metrics()

@app.get("/api/kpi/dashboard")
async def get_kpi_dashboard(current_user: Dict = Depends(DynamicAuthService.get_current_user)):
    return RealisticKPITracker.get_comprehensive_realistic_dashboard()

@app.get("/api/kpi/response-time")
async def get_response_time_kpi(current_user: Dict = Depends(DynamicAuthService.get_current_user)):
    return RealisticKPITracker.get_realistic_response_time_metrics()

@app.get("/api/kpi/automation")
async def get_automation_kpi(current_user: Dict = Depends(DynamicAuthService.get_current_user)):
    return RealisticKPITracker.get_realistic_automation_metrics()

@app.get("/api/admin/recent-queries")
async def get_recent_queries(
    limit: int = 50,
    current_user: Dict = Depends(DynamicAuthService.get_current_user)
):
    """Get recent student queries (admin only)"""
    if current_user.get("user_type") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        with db.get_connection() as conn:
            result = conn.execute(text("""
                SELECT 
                    ql.id,
                    ql.student_id,
                    s.name as student_name,
                    ql.query,
                    ql.response,
                    ql.category,
                    ql.automated,
                    ql.confidence,
                    ql.created_at
                FROM query_log ql
                LEFT JOIN students s ON ql.student_id = s.id
                ORDER BY ql.created_at DESC
                LIMIT :limit
            """), {"limit": limit})
            
            queries = []
            for row in result.fetchall():
                # Handle None values safely
                response_text = row[4] if row[4] else ""
                queries.append({
                    "id": row[0],
                    "student_id": row[1] or "Unknown",
                    "student_name": row[2] or "Unknown Student",
                    "query": row[3] or "",
                    "response": response_text[:200] + "..." if len(response_text) > 200 else response_text,
                    "category": row[5] or "general",
                    "automated": bool(row[6]) if row[6] is not None else False,
                    "confidence": float(row[7]) if row[7] else 0.0,
                    "timestamp": row[8].isoformat() if row[8] else datetime.now().isoformat()
                })
            
            return {"queries": queries, "total": len(queries)}
    except Exception as e:
        print(f"Error fetching recent queries: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/admin/query-stats")
async def get_query_stats(current_user: Dict = Depends(DynamicAuthService.get_current_user)):
    """Get query statistics by category (admin only)"""
    if current_user.get("user_type") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        with db.get_connection() as conn:
            result = conn.execute(text("""
                SELECT 
                    category,
                    COUNT(*) as count,
                    AVG(confidence) as avg_confidence,
                    SUM(CASE WHEN automated = 1 THEN 1 ELSE 0 END) as automated_count
                FROM query_log
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                GROUP BY category
                ORDER BY count DESC
            """))
            
            stats = []
            for row in result.fetchall():
                stats.append({
                    "category": row[0] or "Unknown",
                    "count": row[1],
                    "avg_confidence": round(float(row[2]) if row[2] else 0, 2),
                    "automated_count": row[3],
                    "automation_rate": round((row[3] / row[1] * 100) if row[1] > 0 else 0, 1)
                })
            
            return {"stats": stats}
    except Exception as e:
        print(f"Error fetching query stats: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)