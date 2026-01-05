from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional
from .models import UserType

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    user_type: UserType = UserType.INDIVIDUAL

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Report schemas
class TestResultBase(BaseModel):
    test_name: str
    value: float
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    status: Optional[str] = None

class TestResultResponse(TestResultBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ReportBase(BaseModel):
    report_date: datetime
    notes: Optional[str] = None

class ReportCreate(ReportBase):
    pass

class ReportResponse(ReportBase):
    id: int
    user_id: int
    file_name: str
    uploaded_at: datetime
    test_results: List[TestResultResponse] = []
    
    class Config:
        from_attributes = True

# Analytics schemas
class TrendData(BaseModel):
    test_name: str
    values: List[float]
    dates: List[datetime]
    units: Optional[str] = None
    reference_range: Optional[str] = None
    trend_direction: Optional[str] = None  # "increasing", "decreasing", "stable"
    percentage_change: Optional[float] = None

class TrendResponse(BaseModel):
    trends: List[TrendData]
    summary: dict

class GraphData(BaseModel):
    test_name: str
    labels: List[str]  # Dates as strings
    values: List[float]
    reference_min: Optional[float] = None
    reference_max: Optional[float] = None

class Recommendation(BaseModel):
    test_name: str
    reason: str
    priority: str  # "high", "medium", "low"
    suggested_frequency: Optional[str] = None

class RecommendationsResponse(BaseModel):
    recommendations: List[Recommendation]
