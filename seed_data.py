from datetime import date, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models


def init_db():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.School).count() == 0:
            seed_data(db)
        recompute_volunteer_hours(db)
    finally:
        db.close()


def recompute_volunteer_hours(db: Session):
    from sqlalchemy import func
    star_levels = db.query(models.StarLevel).order_by(models.StarLevel.min_hours.desc()).all()
    volunteers = db.query(models.Volunteer).all()
    for volunteer in volunteers:
        total = db.query(func.sum(models.ServiceRecord.service_hours)).filter(
            models.ServiceRecord.volunteer_id == volunteer.id
        ).scalar() or 0.0
        volunteer.total_service_hours = total
        new_star = None
        for sl in star_levels:
            if total >= sl.min_hours:
                new_star = sl
                break
        volunteer.star_level_id = new_star.id if new_star else None
    db.commit()


def seed_data(db: Session):
    schools = [
        models.School(name="实验小学", contact_person="王老师", contact_phone="13800138001"),
        models.School(name="育才小学", contact_person="李老师", contact_phone="13800138002"),
        models.School(name="向阳小学", contact_person="张老师", contact_phone="13800138003"),
        models.School(name="红领巾小学", contact_person="刘老师", contact_phone="13800138004"),
    ]
    db.add_all(schools)
    db.flush()

    star_levels = [
        models.StarLevel(name="一星级", min_hours=10.0, description="累计服务满10小时"),
        models.StarLevel(name="二星级", min_hours=30.0, description="累计服务满30小时"),
        models.StarLevel(name="三星级", min_hours=60.0, description="累计服务满60小时"),
        models.StarLevel(name="四星级", min_hours=100.0, description="累计服务满100小时"),
        models.StarLevel(name="五星级", min_hours=150.0, description="累计服务满150小时，金牌讲解员"),
    ]
    db.add_all(star_levels)
    db.flush()

    today = date.today()

    volunteers = [
        models.Volunteer(
            name="赵小明", gender="男", birth_date=date(2014, 5, 12),
            school_id=schools[0].id, grade="四年级",
            parent_name="赵先生", parent_phone="13912345678",
            preferred_topic="革命先烈事迹",
            status=models.VolunteerStatus.PENDING_REVIEW,
            registration_date=today - timedelta(days=3),
            notes="孩子表达能力强，热爱历史故事"
        ),
        models.Volunteer(
            name="钱朵朵", gender="女", birth_date=date(2013, 8, 20),
            school_id=schools[1].id, grade="五年级",
            parent_name="钱女士", parent_phone="13912345679",
            preferred_topic="抗日战争历史",
            status=models.VolunteerStatus.IN_TRAINING,
            registration_date=today - timedelta(days=20),
            notes="已完成2次培训课程"
        ),
        models.Volunteer(
            name="孙浩然", gender="男", birth_date=date(2013, 3, 8),
            school_id=schools[2].id, grade="五年级",
            parent_name="孙先生", parent_phone="13912345680",
            preferred_topic="长征故事",
            status=models.VolunteerStatus.PENDING_ASSESSMENT,
            registration_date=today - timedelta(days=45),
            notes="培训全部完成，等待安排考核"
        ),
        models.Volunteer(
            name="李小萌", gender="女", birth_date=date(2012, 11, 15),
            school_id=schools[0].id, grade="六年级",
            parent_name="李先生", parent_phone="13912345681",
            preferred_topic="新中国发展史",
            status=models.VolunteerStatus.CERTIFIED,
            registration_date=today - timedelta(days=90),
            certification_date=today - timedelta(days=60),
            notes="持证上岗，表现优秀"
        ),
        models.Volunteer(
            name="周子轩", gender="男", birth_date=date(2012, 1, 25),
            school_id=schools[3].id, grade="六年级",
            parent_name="周女士", parent_phone="13912345682",
            preferred_topic="雷锋精神",
            status=models.VolunteerStatus.CERTIFIED,
            registration_date=today - timedelta(days=180),
            certification_date=today - timedelta(days=150),
            notes="二星级讲解员，深受观众喜爱"
        ),
        models.Volunteer(
            name="吴雨桐", gender="女", birth_date=date(2011, 7, 3),
            school_id=schools[1].id, grade="七年级",
            parent_name="吴先生", parent_phone="13912345683",
            preferred_topic="改革开放历程",
            status=models.VolunteerStatus.CERTIFIED,
            star_level_id=star_levels[2].id,
            total_service_hours=78.5,
            registration_date=today - timedelta(days=300),
            certification_date=today - timedelta(days=270),
            notes="三星级讲解员，资深志愿者"
        ),
        models.Volunteer(
            name="郑思琪", gender="女", birth_date=date(2010, 9, 18),
            school_id=schools[2].id, grade="八年级",
            parent_name="郑女士", parent_phone="13912345684",
            preferred_topic="社会主义建设",
            status=models.VolunteerStatus.CERTIFIED,
            star_level_id=star_levels[3].id,
            total_service_hours=125.0,
            registration_date=today - timedelta(days=450),
            certification_date=today - timedelta(days=420),
            notes="四星级讲解员，可带新人培训"
        ),
        models.Volunteer(
            name="王浩宇", gender="男", birth_date=date(2009, 12, 1),
            school_id=schools[3].id, grade="九年级",
            parent_name="王先生", parent_phone="13912345685",
            preferred_topic="全面党史",
            status=models.VolunteerStatus.CERTIFIED,
            registration_date=today - timedelta(days=600),
            certification_date=today - timedelta(days=570),
            notes="五星级金牌讲解员，培训助教"
        ),
        models.Volunteer(
            name="陈雨欣", gender="女", birth_date=date(2014, 2, 28),
            school_id=schools[0].id, grade="四年级",
            parent_name="陈先生", parent_phone="13912345686",
            preferred_topic="少年英雄故事",
            status=models.VolunteerStatus.DISABLED,
            registration_date=today - timedelta(days=100),
            notes="审核未通过：年龄偏小，暂不适合讲解工作"
        ),
        models.Volunteer(
            name="韩佳怡", gender="女", birth_date=date(2013, 6, 10),
            school_id=schools[1].id, grade="五年级",
            parent_name="韩女士", parent_phone="13912345687",
            preferred_topic="井冈山精神",
            status=models.VolunteerStatus.PENDING_REVIEW,
            registration_date=today - timedelta(days=1),
            notes="家长代报，孩子有朗诵基础"
        ),
    ]
    db.add_all(volunteers)
    db.flush()

    trainings = [
        models.Training(
            title="讲解员基础礼仪培训",
            training_date=today - timedelta(days=15),
            start_time="09:00", end_time="11:30",
            location="纪念馆培训室A",
            trainer="张主任",
            content="讲解礼仪、站姿、手势、微笑服务规范",
            max_participants=30
        ),
        models.Training(
            title="展品讲解话术训练",
            training_date=today - timedelta(days=10),
            start_time="14:00", end_time="16:30",
            location="纪念馆展厅",
            trainer="李讲师",
            content="重要展品背景介绍、讲解技巧、互动问答方法",
            max_participants=25
        ),
        models.Training(
            title="突发情况应对培训",
            training_date=today - timedelta(days=5),
            start_time="09:00", end_time="11:00",
            location="纪念馆多功能厅",
            trainer="王队长",
            content="观众突发身体不适、走失儿童、设备故障等应急处理",
            max_participants=40
        ),
        models.Training(
            title="高级讲解进阶课程",
            training_date=today - timedelta(days=60),
            start_time="14:00", end_time="17:00",
            location="纪念馆培训室B",
            trainer="专家讲师团",
            content="深度历史背景、情感表达、即兴讲解能力提升",
            max_participants=20
        ),
    ]
    db.add_all(trainings)
    db.flush()

    attendances = [
        models.TrainingAttendance(volunteer_id=volunteers[1].id, training_id=trainings[0].id, attended=1, remarks="学习认真"),
        models.TrainingAttendance(volunteer_id=volunteers[1].id, training_id=trainings[1].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[2].id, training_id=trainings[0].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[2].id, training_id=trainings[1].id, attended=1, remarks="表现积极"),
        models.TrainingAttendance(volunteer_id=volunteers[2].id, training_id=trainings[2].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[3].id, training_id=trainings[0].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[3].id, training_id=trainings[1].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[4].id, training_id=trainings[3].id, attended=1, remarks="课程成绩优秀"),
        models.TrainingAttendance(volunteer_id=volunteers[5].id, training_id=trainings[3].id, attended=1),
        models.TrainingAttendance(volunteer_id=volunteers[6].id, training_id=trainings[3].id, attended=1, remarks="作为助教参与"),
        models.TrainingAttendance(volunteer_id=volunteers[7].id, training_id=trainings[3].id, attended=1, remarks="作为助教参与分享经验"),
    ]
    db.add_all(attendances)

    assessments = [
        models.Assessment(
            volunteer_id=volunteers[3].id,
            assessment_date=today - timedelta(days=60),
            topic="新中国发展史展厅",
            score=88.0,
            result=models.AssessmentResult.PASSED,
            examiner="考评组A",
            comments="讲解流畅，富有感染力，通过考核"
        ),
        models.Assessment(
            volunteer_id=volunteers[4].id,
            assessment_date=today - timedelta(days=150),
            topic="雷锋精神展区",
            score=92.0,
            result=models.AssessmentResult.PASSED,
            examiner="考评组B",
            comments="情感真挚，互动性强，优秀通过"
        ),
        models.Assessment(
            volunteer_id=volunteers[5].id,
            assessment_date=today - timedelta(days=270),
            topic="改革开放主题展厅",
            score=90.5,
            result=models.AssessmentResult.PASSED,
            examiner="考评组A",
            comments="历史知识扎实，讲解条理清晰"
        ),
        models.Assessment(
            volunteer_id=volunteers[6].id,
            assessment_date=today - timedelta(days=420),
            topic="社会主义建设时期",
            score=95.0,
            result=models.AssessmentResult.PASSED,
            examiner="考评组C",
            comments="表现卓越，可作为培训助教候选人"
        ),
        models.Assessment(
            volunteer_id=volunteers[7].id,
            assessment_date=today - timedelta(days=570),
            topic="全馆综合讲解",
            score=97.5,
            result=models.AssessmentResult.PASSED,
            examiner="馆长亲考",
            comments="金牌讲解员水平，全馆通讲能力"
        ),
        models.Assessment(
            volunteer_id=volunteers[2].id,
            assessment_date=today + timedelta(days=3),
            topic="长征故事展区",
            result=models.AssessmentResult.PENDING,
            examiner="待安排考评组",
            comments="培训完成，等待正式考核"
        ),
    ]
    db.add_all(assessments)

    topics = ["革命先烈事迹", "抗日战争历史", "长征故事", "新中国发展史", "雷锋精神", "改革开放历程"]
    locations = ["展厅A", "展厅B", "展厅C", "中央大厅", "专题展区"]
    time_slots = []

    for i in range(10):
        d = today + timedelta(days=i + 2)
        if d.weekday() >= 5:
            time_slots.append(models.TimeSlot(
                slot_date=d, start_time="09:00", end_time="11:00",
                topic=topics[i % len(topics)], location=locations[i % len(locations)],
                status=models.TimeSlotStatus.AVAILABLE
            ))
            time_slots.append(models.TimeSlot(
                slot_date=d, start_time="14:00", end_time="16:00",
                topic=topics[(i + 2) % len(topics)], location=locations[(i + 1) % len(locations)],
                status=models.TimeSlotStatus.AVAILABLE
            ))

    time_slots.append(models.TimeSlot(
        slot_date=today + timedelta(days=3),
        start_time="09:00", end_time="11:00",
        topic="雷锋精神", location="展厅B",
        status=models.TimeSlotStatus.CLAIMED,
        volunteer_id=volunteers[3].id
    ))
    time_slots.append(models.TimeSlot(
        slot_date=today + timedelta(days=4),
        start_time="14:00", end_time="16:00",
        topic="改革开放历程", location="专题展区",
        status=models.TimeSlotStatus.CLAIMED,
        volunteer_id=volunteers[4].id
    ))

    db.add_all(time_slots)
    db.flush()

    service_records = []
    teachers = ["王老师", "李老师", "张老师", "刘老师", "陈老师"]
    ratings = [4, 5, 5, 4, 5, 5, 4]
    hours_pattern = [2.0, 1.5, 2.5, 2.0, 3.0, 1.5, 2.0]

    certified_volunteers = volunteers[3:8]
    target_hours = [12.0, 32.0, 62.0, 102.0, 152.0]

    for vi, v in enumerate(certified_volunteers):
        accumulated = 0.0
        ri = 0
        while accumulated < target_hours[vi]:
            service_date = today - timedelta(days=2 + ri * 2 + vi * 5)
            hours = hours_pattern[(ri + vi) % len(hours_pattern)]
            service_records.append(models.ServiceRecord(
                volunteer_id=v.id,
                time_slot_id=None,
                service_date=service_date,
                service_hours=hours,
                audience_count=20 + ri * 3 + vi * 5,
                teacher_name=teachers[(ri + vi) % len(teachers)],
                teacher_rating=ratings[(ri + vi) % len(ratings)],
                teacher_comments="讲解认真细致，观众反馈良好" if ratings[(ri + vi) % len(ratings)] >= 4 else "基本完成讲解任务，继续努力"
            ))
            accumulated += hours
            ri += 1

    db.add_all(service_records)
    db.commit()
    print("种子数据创建完成！")
    print(f"  - 学校: {db.query(models.School).count()} 所")
    print(f"  - 星级标准: {db.query(models.StarLevel).count()} 个")
    print(f"  - 志愿者: {db.query(models.Volunteer).count()} 名")
    print(f"  - 培训课程: {db.query(models.Training).count()} 场")
    print(f"  - 考核记录: {db.query(models.Assessment).count()} 条")
    print(f"  - 服务记录: {db.query(models.ServiceRecord).count()} 条")
