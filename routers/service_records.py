from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/service-records", tags=["服务记录"])


def update_volunteer_star(volunteer_id: int, db: Session):
    from sqlalchemy import func
    volunteer = db.query(models.Volunteer).filter(models.Volunteer.id == volunteer_id).first()
    if not volunteer:
        return
    total_hours = db.query(func.sum(models.ServiceRecord.service_hours)).filter(
        models.ServiceRecord.volunteer_id == volunteer_id
    ).scalar() or 0.0
    volunteer.total_service_hours = total_hours

    star_levels = db.query(models.StarLevel).order_by(models.StarLevel.min_hours.desc()).all()
    new_star = None
    for sl in star_levels:
        if total_hours >= sl.min_hours:
            new_star = sl
            break
    volunteer.star_level_id = new_star.id if new_star else None
    db.commit()


@router.get("/", response_model=List[schemas.ServiceRecord])
def list_service_records(volunteer_id: int = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(models.ServiceRecord)
    if volunteer_id:
        query = query.filter(models.ServiceRecord.volunteer_id == volunteer_id)
    return query.order_by(models.ServiceRecord.service_date.desc()).offset(skip).limit(limit).all()


@router.get("/{record_id}", response_model=schemas.ServiceRecord)
def get_service_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(models.ServiceRecord).filter(models.ServiceRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="服务记录不存在")
    return record


@router.post("/", response_model=schemas.ServiceRecord)
def create_service_record(record: schemas.ServiceRecordCreate, db: Session = Depends(get_db)):
    volunteer = db.query(models.Volunteer).filter(models.Volunteer.id == record.volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="志愿者不存在")

    if record.time_slot_id:
        slot = db.query(models.TimeSlot).filter(models.TimeSlot.id == record.time_slot_id).first()
        if slot:
            slot.status = models.TimeSlotStatus.COMPLETED

    db_record = models.ServiceRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    update_volunteer_star(record.volunteer_id, db)

    db.refresh(db_record)
    return db_record


@router.delete("/{record_id}")
def delete_service_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(models.ServiceRecord).filter(models.ServiceRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="服务记录不存在")
    vid = record.volunteer_id
    db.delete(record)
    db.commit()
    update_volunteer_star(vid, db)
    return {"message": "删除成功"}
