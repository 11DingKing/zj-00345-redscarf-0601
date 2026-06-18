from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional, List
from models import VolunteerStatus, AssessmentResult, TimeSlotStatus


class SchoolBase(BaseModel):
    name: str
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None


class SchoolCreate(SchoolBase):
    pass


class School(SchoolBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StarLevelBase(BaseModel):
    name: str
    min_hours: float
    description: Optional[str] = None


class StarLevelCreate(StarLevelBase):
    pass


class StarLevel(StarLevelBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VolunteerBase(BaseModel):
    name: str
    gender: Optional[str] = None
    birth_date: Optional[date] = None
    school_id: int
    grade: Optional[str] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None
    preferred_topic: Optional[str] = None
    notes: Optional[str] = None


class VolunteerCreate(VolunteerBase):
    pass


class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    birth_date: Optional[date] = None
    school_id: Optional[int] = None
    grade: Optional[str] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None
    preferred_topic: Optional[str] = None
    status: Optional[VolunteerStatus] = None
    star_level_id: Optional[int] = None
    notes: Optional[str] = None


class Volunteer(VolunteerBase):
    id: int
    status: VolunteerStatus
    star_level_id: Optional[int] = None
    total_service_hours: float
    registration_date: date
    certification_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
    school: Optional[School] = None
    star_level: Optional[StarLevel] = None

    class Config:
        from_attributes = True


class VolunteerDetail(Volunteer):
    trainings: List["TrainingAttendance"] = []
    assessments: List["Assessment"] = []
    service_records: List["ServiceRecord"] = []


class ReviewApplication(BaseModel):
    approved: bool
    notes: Optional[str] = None


class TrainingBase(BaseModel):
    title: str
    training_date: date
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    location: Optional[str] = None
    trainer: Optional[str] = None
    content: Optional[str] = None
    max_participants: int = 30


class TrainingCreate(TrainingBase):
    pass


class Training(TrainingBase):
    id: int
    created_at: datetime
    attendances: List["TrainingAttendance"] = []

    class Config:
        from_attributes = True


class TrainingBrief(TrainingBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TrainingAttendanceBase(BaseModel):
    volunteer_id: int
    training_id: int
    attended: int = 0
    remarks: Optional[str] = None


class TrainingAttendanceCreate(TrainingAttendanceBase):
    pass


class TrainingAttendance(TrainingAttendanceBase):
    id: int
    created_at: datetime
    training: Optional[TrainingBrief] = None

    class Config:
        from_attributes = True


class TrainingAssign(BaseModel):
    volunteer_ids: List[int]


class AssessmentBase(BaseModel):
    volunteer_id: int
    assessment_date: date
    topic: Optional[str] = None
    score: Optional[float] = None
    result: AssessmentResult = AssessmentResult.PENDING
    examiner: Optional[str] = None
    comments: Optional[str] = None


class AssessmentCreate(AssessmentBase):
    pass


class AssessmentUpdate(BaseModel):
    assessment_date: Optional[date] = None
    topic: Optional[str] = None
    score: Optional[float] = None
    result: Optional[AssessmentResult] = None
    examiner: Optional[str] = None
    comments: Optional[str] = None


class Assessment(AssessmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TimeSlotBase(BaseModel):
    slot_date: date
    start_time: str
    end_time: str
    topic: Optional[str] = None
    location: Optional[str] = None


class TimeSlotCreate(TimeSlotBase):
    pass


class TimeSlot(TimeSlotBase):
    id: int
    status: TimeSlotStatus
    volunteer_id: Optional[int] = None
    created_at: datetime
    volunteer: Optional[Volunteer] = None

    class Config:
        from_attributes = True


class TimeSlotClaim(BaseModel):
    volunteer_id: int


class ServiceRecordBase(BaseModel):
    volunteer_id: int
    time_slot_id: Optional[int] = None
    service_date: date
    service_hours: float
    audience_count: int = 0
    teacher_name: Optional[str] = None
    teacher_rating: Optional[int] = None
    teacher_comments: Optional[str] = None


class ServiceRecordCreate(ServiceRecordBase):
    pass


class ServiceRecord(ServiceRecordBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SchoolStats(BaseModel):
    school_id: int
    school_name: str
    total_count: int
    pending_review: int
    in_training: int
    pending_assessment: int
    certified: int
    disabled: int
    total_service_hours: float
    assessment_pass_rate: Optional[float] = None


class StarStats(BaseModel):
    star_level_id: Optional[int]
    star_name: str
    volunteer_count: int
    total_service_hours: float


class MonthlyStats(BaseModel):
    year: int
    month: int
    registered_count: int
    certified_count: int
    total_service_hours: float
    assessment_count: int
    assessment_pass_count: int
    assessment_pass_rate: Optional[float] = None


class OverviewStats(BaseModel):
    total_volunteers: int
    pending_review: int
    in_training: int
    pending_assessment: int
    certified: int
    disabled: int
    total_service_hours: float
    this_month_new: int
    this_month_service_hours: float


Volunteer.model_rebuild()
VolunteerDetail.model_rebuild()
Training.model_rebuild()
TrainingBrief.model_rebuild()
