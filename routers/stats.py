from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List
from database import get_db
import models, schemas
from datetime import date, datetime

router = APIRouter(prefix="/api/stats", tags=["统计分析"])


@router.get("/overview", response_model=schemas.OverviewStats)
def get_overview_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(models.Volunteer.id)).scalar() or 0
    pending_review = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.status == models.VolunteerStatus.PENDING_REVIEW
    ).scalar() or 0
    in_training = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.status == models.VolunteerStatus.IN_TRAINING
    ).scalar() or 0
    pending_assessment = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.status == models.VolunteerStatus.PENDING_ASSESSMENT
    ).scalar() or 0
    certified = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.status == models.VolunteerStatus.CERTIFIED
    ).scalar() or 0
    disabled = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.status == models.VolunteerStatus.DISABLED
    ).scalar() or 0
    total_hours = db.query(func.sum(models.ServiceRecord.service_hours)).scalar() or 0.0

    today = date.today()
    month_start = date(today.year, today.month, 1)
    this_month_new = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.registration_date >= month_start
    ).scalar() or 0
    this_month_hours = db.query(func.sum(models.ServiceRecord.service_hours)).filter(
        models.ServiceRecord.service_date >= month_start
    ).scalar() or 0.0

    return schemas.OverviewStats(
        total_volunteers=total,
        pending_review=pending_review,
        in_training=in_training,
        pending_assessment=pending_assessment,
        certified=certified,
        disabled=disabled,
        total_service_hours=float(total_hours),
        this_month_new=this_month_new,
        this_month_service_hours=float(this_month_hours)
    )


@router.get("/by-school", response_model=List[schemas.SchoolStats])
def get_stats_by_school(db: Session = Depends(get_db)):
    schools = db.query(models.School).all()
    result = []

    for school in schools:
        volunteers_in_school = db.query(models.Volunteer).filter(
            models.Volunteer.school_id == school.id
        ).all()

        total = len(volunteers_in_school)
        pending_review = sum(1 for v in volunteers_in_school if v.status == models.VolunteerStatus.PENDING_REVIEW)
        in_training = sum(1 for v in volunteers_in_school if v.status == models.VolunteerStatus.IN_TRAINING)
        pending_assessment = sum(1 for v in volunteers_in_school if v.status == models.VolunteerStatus.PENDING_ASSESSMENT)
        certified = sum(1 for v in volunteers_in_school if v.status == models.VolunteerStatus.CERTIFIED)
        disabled = sum(1 for v in volunteers_in_school if v.status == models.VolunteerStatus.DISABLED)

        volunteer_ids = [v.id for v in volunteers_in_school]
        total_hours = 0.0
        if volunteer_ids:
            total_hours = db.query(func.sum(models.ServiceRecord.service_hours)).filter(
                models.ServiceRecord.volunteer_id.in_(volunteer_ids)
            ).scalar() or 0.0

        pass_rate = None
        if volunteer_ids:
            total_assess = db.query(func.count(models.Assessment.id)).filter(
                models.Assessment.volunteer_id.in_(volunteer_ids),
                models.Assessment.result != models.AssessmentResult.PENDING
            ).scalar() or 0
            passed_assess = db.query(func.count(models.Assessment.id)).filter(
                models.Assessment.volunteer_id.in_(volunteer_ids),
                models.Assessment.result == models.AssessmentResult.PASSED
            ).scalar() or 0
            if total_assess > 0:
                pass_rate = round(passed_assess / total_assess * 100, 2)

        result.append(schemas.SchoolStats(
            school_id=school.id,
            school_name=school.name,
            total_count=total,
            pending_review=pending_review,
            in_training=in_training,
            pending_assessment=pending_assessment,
            certified=certified,
            disabled=disabled,
            total_service_hours=float(total_hours),
            assessment_pass_rate=pass_rate
        ))

    return sorted(result, key=lambda x: -x.total_count)


@router.get("/by-star", response_model=List[schemas.StarStats])
def get_stats_by_star(db: Session = Depends(get_db)):
    star_levels = db.query(models.StarLevel).order_by(models.StarLevel.min_hours).all()
    result = []

    no_star_count = db.query(func.count(models.Volunteer.id)).filter(
        models.Volunteer.star_level_id.is_(None)
    ).scalar() or 0
    no_star_hours = db.query(func.sum(models.ServiceRecord.service_hours)).join(
        models.Volunteer, models.ServiceRecord.volunteer_id == models.Volunteer.id
    ).filter(
        models.Volunteer.star_level_id.is_(None)
    ).scalar() or 0.0
    result.append(schemas.StarStats(
        star_level_id=None,
        star_name="未评星",
        volunteer_count=no_star_count,
        total_service_hours=float(no_star_hours)
    ))

    for sl in star_levels:
        count = db.query(func.count(models.Volunteer.id)).filter(
            models.Volunteer.star_level_id == sl.id
        ).scalar() or 0
        hours = db.query(func.sum(models.ServiceRecord.service_hours)).join(
            models.Volunteer, models.ServiceRecord.volunteer_id == models.Volunteer.id
        ).filter(
            models.Volunteer.star_level_id == sl.id
        ).scalar() or 0.0
        result.append(schemas.StarStats(
            star_level_id=sl.id,
            star_name=sl.name,
            volunteer_count=count,
            total_service_hours=float(hours)
        ))

    return result


@router.get("/monthly", response_model=List[schemas.MonthlyStats])
def get_monthly_stats(year: int = None, months: int = 12, db: Session = Depends(get_db)):
    today = date.today()
    if not year:
        year = today.year

    result = []
    for m in range(1, 13):
        if m > today.month and year >= today.year:
            continue
        month_start = date(year, m, 1)
        if m == 12:
            month_end = date(year, 12, 31)
        else:
            month_end = date(year, m + 1, 1) if False else date(year, m, 28)

        from calendar import monthrange
        last_day = monthrange(year, m)[1]
        month_end = date(year, m, last_day)

        registered = db.query(func.count(models.Volunteer.id)).filter(
            and_(
                models.Volunteer.registration_date >= month_start,
                models.Volunteer.registration_date <= month_end
            )
        ).scalar() or 0

        certified = db.query(func.count(models.Volunteer.id)).filter(
            and_(
                models.Volunteer.certification_date >= month_start,
                models.Volunteer.certification_date <= month_end
            )
        ).scalar() or 0

        service_hours = db.query(func.sum(models.ServiceRecord.service_hours)).filter(
            and_(
                models.ServiceRecord.service_date >= month_start,
                models.ServiceRecord.service_date <= month_end
            )
        ).scalar() or 0.0

        total_assess = db.query(func.count(models.Assessment.id)).filter(
            and_(
                models.Assessment.assessment_date >= month_start,
                models.Assessment.assessment_date <= month_end,
                models.Assessment.result != models.AssessmentResult.PENDING
            )
        ).scalar() or 0

        passed_assess = db.query(func.count(models.Assessment.id)).filter(
            and_(
                models.Assessment.assessment_date >= month_start,
                models.Assessment.assessment_date <= month_end,
                models.Assessment.result == models.AssessmentResult.PASSED
            )
        ).scalar() or 0

        pass_rate = None
        if total_assess > 0:
            pass_rate = round(passed_assess / total_assess * 100, 2)

        result.append(schemas.MonthlyStats(
            year=year,
            month=m,
            registered_count=registered,
            certified_count=certified,
            total_service_hours=float(service_hours),
            assessment_count=total_assess,
            assessment_pass_count=passed_assess,
            assessment_pass_rate=pass_rate
        ))

    return result[-months:]
