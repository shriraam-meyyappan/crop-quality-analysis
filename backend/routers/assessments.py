from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
import json

import models, schemas
from database import get_db
from routers.auth import get_current_user
from services.vision_service import analyze_crop_image

router = APIRouter(prefix="/assessments", tags=["assessments"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/analyze", response_model=schemas.AIAnalysisResult)
async def analyze_image(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user)
):
    """Upload an image and get AI suggestions without saving."""
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")
    
    contents = await file.read()
    result = analyze_crop_image(contents)
    return result

@router.post("/", response_model=schemas.Assessment)
async def create_assessment(
    lot_id: str = Form(...),
    grade: str = Form(...),
    variety: str = Form(...),
    quality_notes: str = Form(...), # JSON string of list
    defects: str = Form(...), # JSON string of list
    confidence: float = Form(...),
    is_manual_override: bool = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Save an assessment with an uploaded image."""
    # 1. Save Image
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")
    
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    image_url = f"/uploads/{unique_filename}" # Serve statically
    
    # 2. Create Sample
    new_sample = models.Sample(
        lot_id=lot_id,
        image_url=image_url,
        inspector_id=current_user.id
    )
    db.add(new_sample)
    db.commit()
    db.refresh(new_sample)
    
    # 3. Create Assessment
    new_assessment = models.Assessment(
        sample_id=new_sample.id,
        grade=grade,
        variety=variety,
        quality_notes=quality_notes,
        defects=defects,
        confidence=confidence,
        is_manual_override=is_manual_override
    )
    db.add(new_assessment)
    db.commit()
    db.refresh(new_assessment)
    
    return new_assessment

@router.get("/history", response_model=List[schemas.Assessment])
def get_assessment_history(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Get all assessments (for admin/inspector visibility)."""
    return db.query(models.Assessment).all()
