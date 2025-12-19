import random
import re
from typing import Dict, List, Tuple
from datetime import datetime
from app.models.query import QueryResponse
from app.knowledge_base import TECHEDU_KNOWLEDGE_BASE, search_knowledge_base

class RealisticAIService:
    """More realistic AI service with actual limitations and failures"""
    
    @staticmethod
    def classify_intent(message: str) -> str:
        """Realistic intent classification with improved accuracy"""
        message_lower = message.lower()
        
        intent_patterns = {
            "emergency": ["emergency", "urgent", "crisis", "immediate help"],
            "admissions": ["admission", "apply", "application", "deadline", "requirement", "transfer", "credit"],
            "registration": ["register", "enroll", "course", "class", "schedule", "drop", "add", "waitlist"],
            "financial_aid": ["financial", "aid", "scholarship", "tuition", "payment", "fafsa", "loan", "disbursement"],
            "housing": ["housing", "dorm", "room", "roommate", "meal plan"],
            "library": ["library", "book", "study", "database", "research"],
            "academic": ["grade", "gpa", "transcript", "advisor", "graduation"],
            "campus_services": ["parking", "gym", "health", "career", "counseling"],
            "technology": ["wifi", "password", "email", "portal", "software"]
        }
        
        # Calculate confidence scores
        scores = {}
        for category, keywords in intent_patterns.items():
            matches = sum(1 for keyword in keywords if keyword in message_lower)
            if matches > 0:
                base_score = matches / len(keywords)
                noise = random.uniform(-0.05, 0.05)
                scores[category] = max(0, min(1, base_score + noise))
        
        if not scores:
            return "general"
        
        best_category = max(scores.items(), key=lambda x: x[1])
        
        # Reduced misclassification
        if best_category[1] < 0.08 or random.random() < 0.05:
            return "general"
        
        return best_category[0]
    
    @staticmethod
    def generate_response(message: str, student_data: Dict, category: str) -> QueryResponse:
        """Generate realistic responses with varying quality and occasional failures"""
        
        # Simulate system load affecting response time
        system_load = random.uniform(0.1, 1.0)
        base_confidence = 0.85
        
        # Reduce confidence under high load
        if system_load > 0.8:
            base_confidence *= 0.7
        
        # Handle different scenarios realistically
        
        # 1. Emergency - always high priority
        if category == "emergency":
            return QueryResponse(
                text="🚨 For emergencies: Campus Security (555) 123-SAFE or dial 911. Mental health: Counseling (555) 123-HELP.",
                category="emergency",
                confidence=1.0,
                automated=True,
                sources=["emergency.techedu.edu"]
            )
        
        # 2. System overload scenario (1% chance - reduced)
        if random.random() < 0.01:
            return QueryResponse(
                text="I'm experiencing high volume right now. Your estimated wait time is 3-5 minutes. You can also call (555) 123-HELP for immediate assistance.",
                category="system_busy",
                confidence=0.3,
                automated=False,
                sources=["support.techedu.edu"]
            )
        
        # 3. Data unavailable scenario (2% chance - reduced)
        if random.random() < 0.02:
            return QueryResponse(
                text="I'm having trouble accessing your records right now. Please try again in a few minutes or contact Student Services at (555) 123-SERV.",
                category="data_error",
                confidence=0.2,
                automated=False,
                sources=["support.techedu.edu"]
            )
        
        # 4. Complex query requiring human (only if truly complex)
        complex_indicators = ["appeal", "exception", "special case", "complicated", "unique situation", "extenuating"]
        is_complex = any(indicator in message.lower() for indicator in complex_indicators)
        
        if is_complex or (random.random() < 0.03 and len(message.split()) > 25):
            return QueryResponse(
                text=f"This seems like a complex {category} question that requires personal attention. I'm connecting you with a specialist. Expected wait time: 5-10 minutes. Reference #: {random.randint(100000, 999999)}",
                category="escalation",
                confidence=0.4,
                automated=False,
                sources=["support.techedu.edu"]
            )
        
        # 5. Normal processing with realistic variations
        kb_data = TECHEDU_KNOWLEDGE_BASE.get(category, {})
        
        best_match = None
        if kb_data and "faqs" in kb_data:
            best_match = RealisticAIService.find_realistic_match(message, kb_data["faqs"])
        
        # Global fallback: search all categories if no match
        if not best_match:
            for cat_name, cat_data in TECHEDU_KNOWLEDGE_BASE.items():
                if cat_name != category and "faqs" in cat_data:
                    potential_match = RealisticAIService.find_realistic_match(message, cat_data["faqs"])
                    if potential_match:
                        best_match = potential_match
                        category = cat_name
                        break
        
        if best_match:
            response_text = RealisticAIService.generate_realistic_response(
                best_match["answer"], student_data, message
            )
            
            match_confidence = best_match.get("confidence", 0.8)
            final_confidence = min(base_confidence, match_confidence)
            
            return QueryResponse(
                text=response_text,
                category=category,
                confidence=final_confidence,
                automated=True,
                sources=[f"{category}.techedu.edu"]
            )
        
        # 6. Fallback responses by category
        return RealisticAIService.generate_fallback_response(category, student_data)
    
    @staticmethod
    def find_realistic_match(message: str, faqs: List[Dict]) -> Dict:
        """Find FAQ match using multiple strategies"""
        message_lower = message.lower().strip()
        best_score = 0
        best_faq = None
        
        # Remove common stop words
        stop_words = {'i', 'a', 'the', 'is', 'are', 'do', 'does', 'how', 'what', 'when', 'where', 'can', 'my', 'to', 'for'}
        message_words = set(w for w in message_lower.split() if w not in stop_words)
        
        for faq in faqs:
            question_lower = faq["question"].lower()
            question_words = set(w for w in question_lower.split() if w not in stop_words)
            score = 0
            
            # Strategy 1: Direct substring match
            if message_lower in question_lower or question_lower in message_lower:
                score = 0.9
            
            # Strategy 2: Word overlap
            elif len(message_words) > 0 and len(question_words) > 0:
                intersection = len(message_words & question_words)
                score = intersection / max(len(message_words), len(question_words))
            
            # Add small realistic noise
            noise = random.uniform(-0.02, 0.02)
            final_score = max(0, min(1, score + noise))
            
            if final_score > best_score and final_score > 0.25:
                best_score = final_score
                best_faq = faq.copy()
                best_faq["confidence"] = min(0.95, final_score + 0.1)
        
        return best_faq
    
    @staticmethod
    def generate_realistic_response(template: str, student_data: Dict, original_message: str) -> str:
        """Generate response with realistic personalization"""
        
        def safe_get(data, key, default="not available"):
            try:
                value = data.get(key, default)
                if random.random() < 0.02:  # Reduced from 5%
                    return "temporarily unavailable"
                return value
            except:
                return default
        
        fa_data = student_data.get("financial_aid", {})
        housing_data = student_data.get("housing", {})
        response = template
        
        # Add personalization when appropriate
        if "financial aid" in original_message.lower():
            if fa_data.get("amount"):
                response += f" Your current aid package is ${fa_data['amount']:,}."
            if fa_data.get("disbursement_date"):
                response += f" Next disbursement: {fa_data['disbursement_date']}."
        
        elif "gpa" in original_message.lower() or "grade" in original_message.lower():
            gpa = safe_get(student_data, "gpa", "N/A")
            if gpa != "N/A" and gpa != "temporarily unavailable":
                response += f" Your current GPA is {gpa}."
        
        elif "room" in original_message.lower() or "housing" in original_message.lower():
            building = safe_get(housing_data, "building")
            room = safe_get(housing_data, "room")
            if building not in ["not available", "temporarily unavailable"]:
                response += f" You're in {building}, Room {room}."
        
        # Only occasionally add help text (30% of the time)
        if random.random() < 0.3:
            response += " Need more help? Visit support.techedu.edu."
        
        return response
    
    @staticmethod
    def generate_fallback_response(category: str, student_data: Dict) -> QueryResponse:
        """Generate realistic fallback responses"""
        
        fallback_responses = {
            "financial_aid": "For financial aid questions, contact our office at (555) 123-FAID or visit finaid.techedu.edu. Office hours: Mon-Fri 8am-5pm.",
            "registration": "For course registration help, contact the Registrar at (555) 123-REGS or visit registrar.techedu.edu. Peak times may have longer wait times.",
            "housing": "For housing questions, contact Housing Services at (555) 123-HOUS or visit housing.techedu.edu. Emergency maintenance: available 24/7.",
            "academic": "For academic questions, contact your advisor through the Student Portal or call Academic Services at (555) 123-ACAD.",
            "library": "Library services: (555) 123-LIBR or visit library.techedu.edu. Current hours and availability may vary by campus.",
            "technology": "IT Support: (555) 123-TECH or visit help.techedu.edu. For password resets, use the self-service portal.",
            "campus_services": "Campus Services: (555) 123-SERV or visit services.techedu.edu. Hours vary by service and campus location."
        }
        
        base_response = fallback_responses.get(category, 
            "I'd like to help but need to connect you with a specialist. Call (555) 123-HELP or visit support.techedu.edu.")
        
        # Add realistic wait time estimates
        current_hour = datetime.now().hour
        if 9 <= current_hour <= 17:  # Business hours
            wait_estimate = "Current wait time: 2-5 minutes."
        else:
            wait_estimate = "Outside business hours - response within 24 hours or call emergency line."
        
        response_text = f"{base_response} {wait_estimate}"
        
        return QueryResponse(
            text=response_text,
            category=category,
            confidence=0.6,
            automated=True,
            sources=[f"{category}.techedu.edu", "support.techedu.edu"]
        )
    
    @staticmethod
    def get_realistic_metrics() -> Dict:
        """Generate realistic performance metrics with natural variation"""
        
        # Simulate realistic performance variations
        base_time = datetime.now()
        hour = base_time.hour
        
        # Performance varies by time of day
        if 9 <= hour <= 17:  # Business hours - higher load
            avg_response_time = random.uniform(2.8, 4.2)
            automation_rate = random.uniform(68, 75)
            system_load = random.uniform(0.6, 0.9)
        elif 17 <= hour <= 22:  # Evening - moderate load
            avg_response_time = random.uniform(2.1, 3.5)
            automation_rate = random.uniform(72, 78)
            system_load = random.uniform(0.4, 0.7)
        else:  # Night/early morning - low load
            avg_response_time = random.uniform(1.8, 2.8)
            automation_rate = random.uniform(75, 82)
            system_load = random.uniform(0.2, 0.5)
        
        # Occasional system issues (realistic)
        if random.random() < 0.02:  # 2% chance of issues
            avg_response_time *= 2.5
            automation_rate *= 0.7
            system_status = "⚠️ DEGRADED PERFORMANCE"
        else:
            system_status = "✅ OPERATIONAL"
        
        return {
            "avg_response_time_minutes": round(avg_response_time, 1),
            "automation_rate_percentage": round(automation_rate, 1),
            "system_load_percentage": round(system_load * 100, 1),
            "queries_under_5min_percentage": round(85 + random.uniform(-8, 5), 1),
            "satisfaction_score": round(87 + random.uniform(-5, 3), 1),
            "system_status": system_status,
            "active_users": random.randint(280, 420),
            "peak_concurrent_users": random.randint(380, 500),
            "database_response_time_ms": random.randint(35, 85),
            "api_response_time_ms": random.randint(95, 180)
        }