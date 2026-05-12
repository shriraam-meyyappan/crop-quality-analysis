from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any

import models
from database import get_db
from routers.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/summary", response_model=Dict[str, Any])
def get_analytics_summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get aggregated data for the farmer/admin dashboard."""
    
    # 1. Total Assessments
    total_assessments = db.query(models.Assessment).count()
    
    # 2. Grade Distribution
    grade_distribution = db.query(
        models.Assessment.grade, func.count(models.Assessment.id)
    ).group_by(models.Assessment.grade).all()
    
    grades = [{"grade": g[0], "count": g[1]} for g in grade_distribution]
    
    # 3. Variety Distribution
    variety_distribution = db.query(
        models.Assessment.variety, func.count(models.Assessment.id)
    ).group_by(models.Assessment.variety).all()
    
    varieties = [{"variety": v[0], "count": v[1]} for v in variety_distribution]
    
    # 4. Average Confidence
    avg_confidence = db.query(func.avg(models.Assessment.confidence)).scalar() or 0.0
    
    return {
        "total_assessments": total_assessments,
        "grade_distribution": grades,
        "variety_distribution": varieties,
        "average_ai_confidence": round(avg_confidence * 100, 2)
    }
