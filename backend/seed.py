from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models
from routers.auth import get_password_hash
import json

def seed_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 1. Check if admin exists
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        print("Creating admin user...")
        admin = models.User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            role=models.RoleEnum.ADMIN
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)

    # Check if inspector exists
    inspector = db.query(models.User).filter(models.User.username == "inspector").first()
    if not inspector:
        print("Creating inspector user...")
        inspector = models.User(
            username="inspector",
            hashed_password=get_password_hash("inspector123"),
            role=models.RoleEnum.INSPECTOR
        )
        db.add(inspector)
        db.commit()
        db.refresh(inspector)

    # 2. Add some seed assessments if empty
    if db.query(models.Sample).count() == 0:
        print("Creating seed samples and assessments...")
        sample1 = models.Sample(lot_id="LOT-1001", image_url="/uploads/mock1.jpg", inspector_id=inspector.id)
        sample2 = models.Sample(lot_id="LOT-1002", image_url="/uploads/mock2.jpg", inspector_id=inspector.id)
        
        db.add(sample1)
        db.add(sample2)
        db.commit()
        db.refresh(sample1)
        db.refresh(sample2)

        assessment1 = models.Assessment(
            sample_id=sample1.id,
            grade="A",
            variety="Wheat",
            quality_notes=json.dumps(["Clean grains", "Uniform color"]),
            defects=json.dumps([]),
            confidence=0.95
        )
        assessment2 = models.Assessment(
            sample_id=sample2.id,
            grade="B",
            variety="Maize",
            quality_notes=json.dumps(["Some broken grains"]),
            defects=json.dumps(["Weevil damage"]),
            confidence=0.88
        )
        
        db.add(assessment1)
        db.add(assessment2)
        db.commit()
        print("Seed data successfully added.")
    else:
        print("Database already contains data. Skipping seed.")

    db.close()

if __name__ == "__main__":
    seed_db()
