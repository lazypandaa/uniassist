from fastapi import APIRouter, HTTPException
from typing import List, Dict
from app.database import db
from sqlalchemy import text

router = APIRouter()

@router.get("/api/students/emails")
async def get_student_emails():
    """Get list of student emails for login (first 20 for demo)"""
    try:
        with db.get_connection() as conn:
            result = conn.execute(text("""
                SELECT email, name, id 
                FROM students 
                ORDER BY name 
                LIMIT 20
            """))
            
            students = []
            for row in result.fetchall():
                students.append({
                    "email": str(row[0]) if row[0] else "",
                    "name": str(row[1]) if row[1] else "Unknown",
                    "student_id": str(row[2]) if row[2] else ""
                })
            
            return {
                "students": students,
                "login_info": "Use any email with password 'demo123' or the student ID"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))