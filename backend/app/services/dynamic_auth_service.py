from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import os
from app.database import db
from sqlalchemy import text

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class DynamicAuthService:
    @staticmethod
    def verify_password(plain_password: str, student_id: str) -> bool:
        # Accept "demo123" or student ID as password for demo
        return plain_password in ["demo123", student_id]
    
    @staticmethod
    def authenticate_admin(username: str, password: str) -> Optional[Dict]:
        """Authenticate admin user"""
        try:
            with db.get_connection() as conn:
                result = conn.execute(
                    text("SELECT id, username, full_name, email, role FROM admins WHERE username = :username"),
                    {"username": username}
                )
                admin = result.fetchone()
                
                if not admin or password != "admin":
                    return None
                
                return {
                    "username": admin[1],
                    "user_id": str(admin[0]),
                    "name": admin[2],
                    "email": admin[3],
                    "role": admin[4],
                    "user_type": "admin"
                }
        except Exception as e:
            print(f"Admin authentication error: {e}")
            return None
    
    @staticmethod
    def authenticate_student(username: str, password: str) -> Optional[Dict]:
        """Authenticate student user"""
        try:
            with db.get_connection() as conn:
                result = conn.execute(
                    text("SELECT id, name, email FROM students WHERE email = :email"),
                    {"email": username}
                )
                student = result.fetchone()
                
                if not student:
                    return None
                
                student_id = str(student[0])
                student_name = student[1]
                student_email = student[2]
                
                if DynamicAuthService.verify_password(password, student_id):
                    return {
                        "username": student_email,
                        "user_id": student_id,
                        "student_id": student_id,
                        "name": student_name,
                        "role": "student",
                        "user_type": "student"
                    }
                return None
        except Exception as e:
            print(f"Student authentication error: {e}")
            return None
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Optional[Dict]:
        """Authenticate admin or student"""
        # Try admin first (no @ in username)
        if "@" not in username:
            admin = DynamicAuthService.authenticate_admin(username, password)
            if admin:
                return admin
        
        # Try student
        student = DynamicAuthService.authenticate_student(username, password)
        if student:
            return student
        
        return None
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get("sub")
            user_type: str = payload.get("user_type", "student")
            if username is None:
                raise credentials_exception
        except JWTError:
            raise credentials_exception
        
        # Get user from database
        try:
            with db.get_connection() as conn:
                if user_type == "admin":
                    result = conn.execute(
                        text("SELECT id, username, full_name, email, role FROM admins WHERE username = :username"),
                        {"username": username}
                    )
                    admin = result.fetchone()
                    if not admin:
                        raise credentials_exception
                    return {
                        "username": admin[1],
                        "user_id": str(admin[0]),
                        "name": admin[2],
                        "email": admin[3],
                        "role": admin[4],
                        "user_type": "admin"
                    }
                else:
                    result = conn.execute(
                        text("SELECT id, name, email FROM students WHERE email = :email"),
                        {"email": username}
                    )
                    student = result.fetchone()
                    
                    if not student:
                        raise credentials_exception
                    
                    student_id = str(student[0])
                    student_name = student[1]
                    student_email = student[2]
                    
                    return {
                        "username": student_email,
                        "user_id": student_id,
                        "student_id": student_id,
                        "name": student_name,
                        "role": "student",
                        "user_type": "student"
                    }
        except Exception:
            raise credentials_exception