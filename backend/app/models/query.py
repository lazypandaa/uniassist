from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

class QueryRequest(BaseModel):
    student_id: str
    message: str
    history: Optional[List[Dict[str, str]]] = None

class QueryResponse(BaseModel):
    text: str
    category: str
    confidence: float
    automated: bool
    timestamp: datetime = datetime.now()
    sources: List[str] = []