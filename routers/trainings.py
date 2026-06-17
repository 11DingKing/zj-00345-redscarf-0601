from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/trainings", tags=["培训管理"])


@router.get("/", response_model=List[schemas.Training])
def list_trainings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Training).offset(skip).limit(limit).all()


@router.get("/{training_id}", response_model=schemas.Training)
def get_training(training_id: int, db: Session = Depends(get_db)):
    training = db.query(models.Training).filter(models.Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训不存在")
    return training


@router.post("/", response_model=schemas.Training)
def create_training(training: schemas.TrainingCreate, db: Session = Depends(get_db)):
    db_training = models.Training(**training.model_dump())
    db.add(db_training)
    db.commit()
    db.refresh(db_training)
    return db_training


@router.post("/{training_id}/assign", response_model=dict)
def assign_volunteers(training_id: int, assign: schemas.TrainingAssign, db: Session = Depends(get_db)):
    training = db.query(models.Training).filter(models.Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训不存在")
    assigned = []
    for vid in assign.volunteer_ids:
        volunteer = db.query(models.Volunteer).filter(models.Volunteer.id == vid).first()
        if volunteer and volunteer.status in [models.VolunteerStatus.IN_TRAINING, models.VolunteerStatus.PENDING_REVIEW]:
            existing = db.query(models.TrainingAttendance).filter(
                models.TrainingAttendance.training_id == training_id,
                models.TrainingAttendance.volunteer_id == vid
            ).first()
            if not existing:
                attendance = models.TrainingAttendance(
                    volunteer_id=vid,
                    training_id=training_id
                )
                db.add(attendance)
                assigned.append(vid)
    db.commit()
    return {"assigned_count": len(assigned), "assigned_ids": assigned}


@router.post("/attendance/{attendance_id}/mark")
def mark_attendance(attendance_id: int, attended: int = 1, remarks: str = None, db: Session = Depends(get_db)):
    attendance = db.query(models.TrainingAttendance).filter(models.TrainingAttendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(status_code=404, detail="考勤记录不存在")
    attendance.attended = attended
    if remarks:
        attendance.remarks = remarks
    db.commit()
    return {"message": "考勤已更新"}


@router.delete("/{training_id}")
def delete_training(training_id: int, db: Session = Depends(get_db)):
    training = db.query(models.Training).filter(models.Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训不存在")
    db.delete(training)
    db.commit()
    return {"message": "删除成功"}
