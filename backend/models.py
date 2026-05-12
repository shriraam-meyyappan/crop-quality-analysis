from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text, Enum
from sqlalchemy.orm import relationship
import enum
from datetime import datetime
from database import Base

class RoleEnum(str, enum.Enum):
    ADMIN = "admin"
    INSPECTOR = "inspector"
    FARMER = "farmer"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(Enum(RoleEnum), default=RoleEnum.INSPECTOR)
    
    samples = relationship("Sample", back_populates="inspector")

class Sample(Base):
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True)
    lot_id = Column(String, index=True)
    image_url = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    inspector_id = Column(Integer, ForeignKey("users.id"))
    
    inspector = relationship("User", back_populates="samples")
    assessment = relationship("Assessment", back_populates="sample", uselist=False)

class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"))
    grade = Column(String, index=True)
    variety = Column(String, index=True)
    quality_notes = Column(Text) # Stored as JSON string
    defects = Column(Text) # Stored as JSON string
    confidence = Column(Float)
    is_manual_override = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    sample = relationship("Sample", back_populates="assessment")
