from typing import Dict, Optional
from app.database import db

class DataService:
    @staticmethod
    def get_student(student_id: str) -> Optional[Dict]:
        return db.get_student(student_id)