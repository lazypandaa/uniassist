from pydantic import BaseModel, EmailStr
from typing import List, Optional

class CourseModel(BaseModel):
    code: str
    name: str
    credits: int
    grade: Optional[str] = None

class FinancialAidModel(BaseModel):
    status: str
    amount: float
    disbursement_date: str

class HousingModel(BaseModel):
    building: str
    room: str
    move_in_date: str

class StudentModel(BaseModel):
    id: str
    name: str
    email: EmailStr
    program: str
    year: int
    gpa: float
    financial_aid: FinancialAidModel
    courses: List[CourseModel]
    housing: HousingModel