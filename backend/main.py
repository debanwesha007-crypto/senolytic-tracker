from adherence import calculate_adherence
from datetime import date,timedelta
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db
from phases import compute_phases

Base.metadata.create_all(engine)

app = FastAPI(title="Senolytic & NAD+ Protocol Tracker")

# Open CORS is fine for a hackathon demo; tighten before any real deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "status": "ok",
        "note": "Tracking and reflection tool only. Not medical advice.",
    }


# ---------- Protocols ----------
@app.get("/protocols", response_model=list[schemas.ProtocolOut])
def list_protocols(db: Session = Depends(get_db)):
    return db.scalars(select(models.Protocol)).all()


@app.post("/protocols", response_model=schemas.ProtocolOut)
def create_protocol(body: schemas.ProtocolCreate, db: Session = Depends(get_db)):
    obj = models.Protocol(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# ---------- Dose logs ----------
@app.get("/doses", response_model=list[schemas.DoseOut])
def list_doses(protocol_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = select(models.DoseLog).order_by(models.DoseLog.taken_at)
    if protocol_id is not None:
        q = q.where(models.DoseLog.protocol_id == protocol_id)
    return db.scalars(q).all()


@app.post("/doses", response_model=schemas.DoseOut)
def log_dose(body: schemas.DoseCreate, db: Session = Depends(get_db)):
    if db.get(models.Protocol, body.protocol_id) is None:
        raise HTTPException(404, "Protocol not found")
    obj = models.DoseLog(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj
# ---------- Adherence ----------
@app.get("/adherence")
def get_adherence(db: Session = Depends(get_db)):
    """
    Calculate adherence from scheduled protocol days versus
    unique days on which a dose was actually logged.
    """

    protocols = db.scalars(
        select(models.Protocol).where(models.Protocol.active == True)
    ).all()

    today = date.today()

    # Get all logged doses for active protocols
    protocol_ids = [p.id for p in protocols]

    if protocol_ids:
        doses = db.scalars(
            select(models.DoseLog).where(
                models.DoseLog.protocol_id.in_(protocol_ids)
            )
        ).all()
    else:
        doses = []

    logged_by_protocol = {}

    for dose in doses:
        logged_by_protocol.setdefault(dose.protocol_id, set()).add(
            dose.taken_at.date()
        )

    total_expected = 0
    total_logged = 0
    protocol_results = []

    for protocol in protocols:
        if protocol.start_date > today:
            protocol_results.append({
                "protocol_id": protocol.id,
                "protocol": protocol.name,
                "expected": 0,
                "logged": 0,
                "adherence": 0,
            })
            continue

        expected_days = set()

        current = protocol.start_date

        while current <= today:
            if protocol.schedule_type == "daily":
                expected_days.add(current)

            elif protocol.schedule_type == "cycle":
                on_days = protocol.cycle_on_days or 0
                off_days = protocol.cycle_off_days or 0
                cycle_length = on_days + off_days

                if cycle_length > 0:
                    day_index = (current - protocol.start_date).days

                    if day_index % cycle_length < on_days:
                        expected_days.add(current)

            current += timedelta(days=1)

        logged_days = logged_by_protocol.get(protocol.id, set())

        # Only count doses that fall on scheduled days.
        logged_on_schedule = expected_days.intersection(logged_days)

        expected_count = len(expected_days)
        logged_count = len(logged_on_schedule)

        adherence = (
            round((logged_count / expected_count) * 100, 1)
            if expected_count
            else 0
        )

        total_expected += expected_count
        total_logged += logged_count

        protocol_results.append({
            "protocol_id": protocol.id,
            "protocol": protocol.name,
            "expected": expected_count,
            "logged": logged_count,
            "adherence": adherence,
        })

    overall = (
        round((total_logged / total_expected) * 100, 1)
        if total_expected
        else 0
    )

    # Calculate current consecutive scheduled-dose streak.
    streak = 0

    if protocols:
        check_day = today

        while True:
            scheduled_today = False
            logged_today = False

            for protocol in protocols:
                if protocol.start_date > check_day:
                    continue

                if protocol.schedule_type == "daily":
                    scheduled = check_day >= protocol.start_date

                else:
                    on_days = protocol.cycle_on_days or 0
                    off_days = protocol.cycle_off_days or 0
                    cycle_length = on_days + off_days

                    if cycle_length > 0:
                        day_index = (check_day - protocol.start_date).days
                        scheduled = (
                            day_index % cycle_length < on_days
                        )
                    else:
                        scheduled = False

                if scheduled:
                    scheduled_today = True

                    logged_days = logged_by_protocol.get(protocol.id, set())

                    if check_day in logged_days:
                        logged_today = True
                        break

            if not scheduled_today:
                break

            if not logged_today:
                break

            streak += 1
            check_day -= timedelta(days=1)

    return {
        "adherence": overall,
        "expected": total_expected,
        "logged": total_logged,
        "streak": streak,
        "protocols": protocol_results,
    }


# ---------- Biomarkers ----------
@app.get("/biomarkers", response_model=list[schemas.BiomarkerOut])
def list_biomarkers(name: Optional[str] = None, db: Session = Depends(get_db)):
    q = select(models.Biomarker).order_by(models.Biomarker.measured_on)
    if name:
        q = q.where(models.Biomarker.name == name)
    return db.scalars(q).all()


@app.post("/biomarkers", response_model=schemas.BiomarkerOut)
def add_biomarker(body: schemas.BiomarkerCreate, db: Session = Depends(get_db)):
    obj = models.Biomarker(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# ---------- Daily check-ins ----------
@app.get("/check-ins", response_model=list[schemas.CheckInOut])
def list_check_ins(db: Session = Depends(get_db)):
    return db.scalars(select(models.CheckIn).order_by(models.CheckIn.day)).all()


@app.post("/check-ins", response_model=schemas.CheckInOut)
def upsert_check_in(body: schemas.CheckInCreate, db: Session = Depends(get_db)):
    """One check-in per day: posting the same day again updates it."""
    existing = db.scalar(select(models.CheckIn).where(models.CheckIn.day == body.day))
    if existing:
        for k, v in body.model_dump().items():
            setattr(existing, k, v)
        obj = existing
    else:
        obj = models.CheckIn(**body.model_dump())
        db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# ---------- Phases ----------
@app.get("/phases", response_model=list[schemas.PhaseDay])
def phases(db: Session = Depends(get_db)):
    """Tag each day as on / post / baseline, based on logged senolytic doses."""
    senolytic_ids = db.scalars(
        select(models.Protocol.id).where(models.Protocol.kind == "senolytic")
    ).all()
    if not senolytic_ids:
        return []

    doses = db.scalars(
        select(models.DoseLog).where(models.DoseLog.protocol_id.in_(senolytic_ids))
    ).all()
    on_days = {d.taken_at.date() for d in doses}

    starts = db.scalars(select(models.Protocol.start_date)).all()
    first_checkin = db.scalar(select(models.CheckIn.day).order_by(models.CheckIn.day).limit(1))
    candidates = list(starts) + ([first_checkin] if first_checkin else [])
    start = min(candidates)

    tagged = compute_phases(on_days, start, date.today())
    return [{"day": d, "phase": p} for d, p in tagged.items()]