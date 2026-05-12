from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import enum

class RoleEnum(str, enum.Enum):
    ADMIN = "admin"
    INSPECTOR = "inspector"
    FARMER = "farmer"

# --- Users ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str
    role: RoleEnum = RoleEnum.INSPECTOR

class User(UserBase):
    id: int
    role: RoleEnum

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- AI Output ---
class AIAnalysisResult(BaseModel):
    grade: str
    variety: str
    quality_notes: List[str]
    defects: List[str]
    confidence: float

# --- Assessments ---
class AssessmentBase(BaseModel):
    grade: str
    variety: str
    quality_notes: str # JSON string of list
    defects: str # JSON string of list
    confidence: float
    is_manual_override: bool = False

class AssessmentCreate(AssessmentBase):
    pass

class Assessment(AssessmentBase):
    id: int
    sample_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Samples ---
class SampleBase(BaseModel):
    lot_id: str
    image_url: str

class SampleCreate(SampleBase):
    pass

class Sample(SampleBase):
    id: int
    uploaded_at: datetime
    inspector_id: int
    assessment: Optional[Assessment] = None

    class Config:
        from_attributes = True
