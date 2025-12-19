import random
from typing import Dict
from app.models.query import QueryResponse

KNOWLEDGE_BASE = [
    {
        "category": "financial_aid",
        "keywords": ["financial aid", "scholarship", "tuition", "payment"],
        "responses": [
            "Your financial aid package is ${amount}. Next disbursement: {date}.",
            "To apply for additional aid, complete the FAFSA by March 1."
        ]
    },
    {
        "category": "grades",
        "keywords": ["grade", "gpa", "transcript"],
        "responses": [
            "Your current GPA is {gpa}. You're enrolled in {courseCount} courses.",
            "Official transcripts take 3-5 business days to process."
        ]
    },
    {
        "category": "housing",
        "keywords": ["housing", "dorm", "room"],
        "responses": [
            "You're assigned to {building}, Room {room}.",
            "For maintenance issues, call (555) 123-4567."
        ]
    }
]

class AIService:
    @staticmethod
    def classify_intent(message: str) -> str:
        message_lower = message.lower()
        for kb in KNOWLEDGE_BASE:
            if any(kw in message_lower for kw in kb["keywords"]):
                return kb["category"]
        return "general"
    
    @staticmethod
    def generate_response(message: str, student_data: Dict, category: str) -> QueryResponse:
        kb_item = next((kb for kb in KNOWLEDGE_BASE if kb["category"] == category), None)
        
        if kb_item:
            template = random.choice(kb_item["responses"])
            text = template.format(
                amount=student_data.get("financial_aid", {}).get("amount", 0),
                date=student_data.get("financial_aid", {}).get("disbursement_date", "N/A"),
                gpa=student_data.get("gpa", "N/A"),
                courseCount=len(student_data.get("courses", [])),
                building=student_data.get("housing", {}).get("building", "N/A"),
                room=student_data.get("housing", {}).get("room", "N/A")
            )
            return QueryResponse(
                text=text,
                category=category,
                confidence=0.92,
                automated=True,
                sources=[f"{category}.techedu.edu"]
            )
        
        return QueryResponse(
            text="Let me connect you with a support specialist at (555) 123-4567.",
            category="escalation",
            confidence=0.45,
            automated=False,
            sources=["support.techedu.edu"]
        )