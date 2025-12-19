from typing import Dict, List
from datetime import datetime
from app.models.query import QueryResponse
from app.database import db

class AnalyticsService:
    @staticmethod
    def log_query(student_id: str, query: str, response: QueryResponse):
        db.log_query(
            student_id=student_id,
            query=query,
            response=response.text,
            category=response.category,
            automated=response.automated,
            confidence=response.confidence
        )
    
    @staticmethod
    def get_metrics() -> Dict:
        return db.get_analytics()