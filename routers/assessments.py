from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/assessments", tags=["考核管理"])


@router.get("/", response_model=List[schemas.Assessment])
def list_assessments(volunteer_id: int = None, result: str = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(models.Assessment)
    if volunteer_id:
        query = query.filter(models.Assessment.volunteer_id == volunteer_id)
    if result:
        result_enum = None
        for r in models.AssessmentResult:
            if r.value == result or r.name == result:
                result_enum = r
                break
        if result_enum:
            query = query.filter(models.Assessment.result == result_enum)
    return query.offset(skip).limit(limit).all()


@router.get("/{assessment_id}", response_model=schemas.Assessment)
def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
    assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="考核记录不存在")
    return assessment


@router.post("/", response_model=schemas.Assessment)
def create_assessment(assessment: schemas.AssessmentCreate, db: Session = Depends(get_db)):
    volunteer = db.query(models.Volunteer).filter(models.Volunteer.id == assessment.volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="志愿者不存在")
    db_assessment = models.Assessment(**assessment.model_dump())
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)
    return db_assessment


@router.put("/{assessment_id}", response_model=schemas.Assessment)
def update_assessment(assessment_id: int, update: schemas.AssessmentUpdate, db: Session = Depends(get_db)):
    assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="考核记录不存在")
    update_data = update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(assessment, key, value)
    db.commit()
    db.refresh(assessment)

    volunteer = db.query(models.Volunteer).filter(models.Volunteer.id == assessment.volunteer_id).first()
    if volunteer:
        if assessment.result == models.AssessmentResult.PASSED and volunteer.status == models.VolunteerStatus.PENDING_ASSESSMENT:
            from datetime import date
            volunteer.status = models.VolunteerStatus.CERTIFIED
            volunteer.certification_date = date.today()
            db.commit()
        elif assessment.result == models.AssessmentResult.FAILED and volunteer.status == models.VolunteerStatus.PENDING_ASSESSMENT:
            volunteer.status = models.VolunteerStatus.IN_TRAINING
            db.commit()
    db.refresh(assessment)
    return assessment


@router.delete("/{assessment_id}")
def delete_assessment(assessment_id: int, db: Session = Depends(get_db)):
    assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="考核记录不存在")
    db.delete(assessment)
    db.commit()
    return {"message": "删除成功"}
