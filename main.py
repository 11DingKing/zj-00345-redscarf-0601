from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from seed_data import init_db
from routers import volunteers, trainings, assessments, time_slots, service_records, base_data, stats

Base.metadata.create_all(bind=engine)
init_db()

app = FastAPI(
    title="红领巾讲解员志愿者管理系统",
    description="纪念馆红领巾讲解员志愿者服务端管理系统，支持报名、培训、考核、讲解排班、服务时长积累、星级评定等全流程管理",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(volunteers.router)
app.include_router(trainings.router)
app.include_router(assessments.router)
app.include_router(time_slots.router)
app.include_router(service_records.router)
app.include_router(base_data.router)
app.include_router(stats.router)


@app.get("/", tags=["系统"])
def root():
    return {
        "name": "红领巾讲解员志愿者管理系统",
        "version": "1.0.0",
        "description": "纪念馆红领巾讲解员志愿者服务端管理系统",
        "docs": "/docs",
        "redoc": "/redoc",
        "status_flow": [
            "报名待审 → 培训中 → 待考核 → 已持证 → 已停用"
        ],
        "api_groups": [
            "志愿者管理 (/api/volunteers)",
            "培训管理 (/api/trainings)",
            "考核管理 (/api/assessments)",
            "讲解时段 (/api/time-slots)",
            "服务记录 (/api/service-records)",
            "基础数据 - 学校 & 星级 (/api/schools, /api/star-levels)",
            "统计分析 (/api/stats)"
        ]
    }


@app.get("/api/dashboard", tags=["系统"])
def dashboard():
    from fastapi import Depends
    from sqlalchemy.orm import Session
    from sqlalchemy import func
    from database import get_db
    import models

    db = next(get_db())

    overview = stats.get_overview_stats(db)

    recent_volunteers = db.query(models.Volunteer).order_by(
        models.Volunteer.created_at.desc()
    ).limit(8).all()

    recent_service = db.query(models.ServiceRecord).order_by(
        models.ServiceRecord.service_date.desc()
    ).limit(10).all()

    upcoming_slots = db.query(models.TimeSlot).filter(
        models.TimeSlot.status.in_([models.TimeSlotStatus.AVAILABLE, models.TimeSlotStatus.CLAIMED])
    ).order_by(models.TimeSlot.slot_date, models.TimeSlot.start_time).limit(8).all()

    return {
        "overview": overview,
        "recent_volunteers": recent_volunteers,
        "recent_service_records": recent_service,
        "upcoming_time_slots": upcoming_slots
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
