import random
import re
from typing import Dict, List, Tuple
from datetime import datetime
from app.models.query import QueryResponse
from app.knowledge_base import TECHEDU_KNOWLEDGE_BASE, CAMPUS_INFO, EMERGENCY_CONTACTS, search_knowledge_base

class EnhancedAIService:
    @staticmethod
    def classify_intent(message: str) -> str:
        """Advanced intent classification for TechEdu queries"""
        message_lower = message.lower()
        
        # Priority matching for specific intents
        intent_patterns = {
            "emergency": ["emergency", "urgent", "help me", "crisis", "911"],
            "admissions": ["admission", "apply", "application", "deadline", "requirements"],
            "registration": ["register", "enroll", "course", "class", "schedule", "drop", "add"],
            "financial_aid": ["financial aid", "scholarship", "loan", "fafsa", "tuition", "payment"],
            "housing": ["housing", "dorm", "residence", "room", "roommate"],
            "library": ["library", "book", "research", "database", "study room"],
            "academic": ["grade", "gpa", "transcript", "advisor", "graduation"],
            "campus_services": ["parking", "id card", "health center", "gym"],
            "technology": ["wifi", "password", "email", "portal", "computer"]
        }
        
        # Score each category
        scores = {}
        for category, keywords in intent_patterns.items():
            score = sum(1 for keyword in keywords if keyword in message_lower)
            if score > 0:
                scores[category] = score
        
        # Return highest scoring category
        if scores:
            return max(scores.items(), key=lambda x: x[1])[0]
        
        return "general"
    
    @staticmethod
    def extract_entities(message: str) -> Dict:
        """Extract entities like course codes, dates, amounts from message"""
        entities = {}
        
        # Course codes (e.g., CS101, MATH201)
        course_pattern = r'\b[A-Z]{2,4}\d{3}\b'
        courses = re.findall(course_pattern, message.upper())
        if courses:
            entities['courses'] = courses
        
        # Dollar amounts
        amount_pattern = r'\$([0-9,]+)'
        amounts = re.findall(amount_pattern, message)
        if amounts:
            entities['amounts'] = amounts
        
        # Campus names
        for campus in CAMPUS_INFO.keys():
            if campus.lower() in message.lower():
                entities['campus'] = campus
                break
        
        return entities
    
    @staticmethod
    def generate_response(message: str, student_data: Dict, category: str) -> QueryResponse:
        """Generate intelligent response based on intent and student context"""
        
        # Handle emergency queries immediately
        if category == "emergency":
            return QueryResponse(
                text="🚨 For emergencies, call Campus Security immediately at (555) 123-SAFE or dial 911. For mental health support, contact Counseling Services at (555) 123-HELP.",
                category="emergency",
                confidence=1.0,
                automated=True,
                sources=["emergency.techedu.edu"]
            )
        
        # Extract entities from message
        entities = EnhancedAIService.extract_entities(message)
        
        # Get knowledge base for category
        kb_data = TECHEDU_KNOWLEDGE_BASE.get(category, {})
        
        if kb_data and "faqs" in kb_data:
            # Find best matching FAQ
            best_match = EnhancedAIService.find_best_faq_match(message, kb_data["faqs"])
            
            if best_match:
                # Personalize response with student data
                personalized_text = EnhancedAIService.personalize_response(
                    best_match["answer"], student_data, entities
                )
                
                return QueryResponse(
                    text=personalized_text,
                    category=category,
                    confidence=0.92,
                    automated=True,
                    sources=[f"{category}.techedu.edu"]
                )
        
        # Generate contextual response based on category
        return EnhancedAIService.generate_contextual_response(message, student_data, category, entities)
    
    @staticmethod
    def find_best_faq_match(message: str, faqs: List[Dict]) -> Dict:
        """Find the best matching FAQ for the user's question"""
        message_lower = message.lower()
        best_score = 0
        best_faq = None
        
        for faq in faqs:
            question_lower = faq["question"].lower()
            # Simple keyword matching score
            common_words = set(message_lower.split()) & set(question_lower.split())
            score = len(common_words)
            
            if score > best_score:
                best_score = score
                best_faq = faq
        
        return best_faq if best_score > 0 else None
    
    @staticmethod
    def personalize_response(template: str, student_data: Dict, entities: Dict) -> str:
        """Personalize response template with student-specific data"""
        
        # Student-specific replacements
        replacements = {
            "{name}": student_data.get("name", "Student"),
            "{gpa}": str(student_data.get("gpa", "N/A")),
            "{program}": student_data.get("program", "N/A"),
            "{year}": str(student_data.get("year", "N/A")),
            "{courseCount}": str(len(student_data.get("courses", []))),
            "{building}": student_data.get("housing", {}).get("building", "N/A"),
            "{room}": student_data.get("housing", {}).get("room", "N/A"),
            "{amount}": str(student_data.get("financial_aid", {}).get("amount", 0)),
            "{date}": student_data.get("financial_aid", {}).get("disbursement_date", "N/A")
        }
        
        # Apply replacements
        result = template
        for placeholder, value in replacements.items():
            result = result.replace(placeholder, str(value))
        
        return result
    
    @staticmethod
    def generate_contextual_response(message: str, student_data: Dict, category: str, entities: Dict) -> QueryResponse:
        """Generate contextual response when no direct FAQ match found"""
        
        # Category-specific contextual responses
        if category == "financial_aid":
            fa_data = student_data.get("financial_aid", {})
            text = f"Your current financial aid status is {fa_data.get('status', 'Unknown')}. "
            if fa_data.get('amount'):
                text += f"Your package amount is ${fa_data['amount']:,}. "
            text += "For specific questions, contact Financial Aid at (555) 123-FAID or visit finaid.techedu.edu."
            
        elif category == "academic":
            courses = student_data.get("courses", [])
            text = f"You're currently enrolled in {len(courses)} courses with a GPA of {student_data.get('gpa', 'N/A')}. "
            text += "For academic advising, contact your advisor through the Student Portal."
            
        elif category == "housing":
            housing = student_data.get("housing", {})
            if housing.get('building'):
                text = f"You're assigned to {housing['building']}, Room {housing.get('room', 'N/A')}. "
            else:
                text = "You don't appear to have on-campus housing assigned. "
            text += "For housing questions, contact Housing Services at housing.techedu.edu."
            
        else:
            # General escalation response
            text = f"I understand you're asking about {category}. Let me connect you with a specialist who can help. "
            text += "You can also visit support.techedu.edu or call (555) 123-HELP for immediate assistance."
        
        return QueryResponse(
            text=text,
            category=category,
            confidence=0.75,
            automated=True,
            sources=[f"{category}.techedu.edu", "support.techedu.edu"]
        )
    
    @staticmethod
    def should_escalate(message: str, confidence: float) -> bool:
        """Determine if query should be escalated to human staff"""
        escalation_triggers = [
            "speak to someone", "human", "representative", "complaint",
            "not working", "error", "problem", "issue", "frustrated"
        ]
        
        message_lower = message.lower()
        has_escalation_trigger = any(trigger in message_lower for trigger in escalation_triggers)
        
        return confidence < 0.6 or has_escalation_trigger