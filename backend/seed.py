"""
Generates SYNTHETIC demo data (fixed random seed, so it is reproducible).
It is fabricated for the demo only and must never be presented as real results.

Run:  python seed.py
"""
import random
from datetime import date, datetime, time, timedelta

from database import Base, SessionLocal, engine
import models

random.seed(42)

TOTAL_DAYS = 70
SENOLYTIC_ON_DAYS = [7, 35, 63]  # day offsets where a 2-day "on" window starts (28-day cycle)
ON_WINDOW_LEN = 2


def clamp(x, lo=1, hi=10):
    return max(lo, min(hi, round(x)))


def days_since_last_window(offset):
    """How many days after the most recent senolytic window ended (None if none yet)."""
    gaps = [offset - (s + ON_WINDOW_LEN - 1) for s in SENOLYTIC_ON_DAYS if offset >= s + ON_WINDOW_LEN - 1]
    return min(gaps) if gaps else None


def seed():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()

    start = date.today() - timedelta(days=TOTAL_DAYS)

    senolytic = models.Protocol(
        name="Senolytic cycle", kind="senolytic", compound="Fisetin",
        dose_label="1 serving (demo)", schedule_type="cycle",
        cycle_on_days=ON_WINDOW_LEN, cycle_off_days=26, start_date=start,
    )
    nad = models.Protocol(
        name="NAD+ support", kind="nad", compound="NMN",
        dose_label="1 capsule (demo)", schedule_type="daily", start_date=start,
    )
    db.add_all([senolytic, nad])
    db.flush()

    for offset in range(TOTAL_DAYS):
        day = start + timedelta(days=offset)

        # NAD+ precursor: daily, ~90% adherence
        if random.random() < 0.9:
            taken = datetime.combine(day, time(8, random.randint(0, 40)))
            db.add(models.DoseLog(protocol_id=nad.id, taken_at=taken))

        # Senolytic: only on window days
        if any(s <= offset < s + ON_WINDOW_LEN for s in SENOLYTIC_ON_DAYS):
            taken = datetime.combine(day, time(9, random.randint(0, 30)))
            db.add(models.DoseLog(protocol_id=senolytic.id, taken_at=taken))

        # Daily check-in with noise, plus a mild synthetic bump after each window
        since = days_since_last_window(offset)
        bump = 0.9 if since is not None and since <= 10 else 0.0
        side_effects = ""
        if any(s <= offset < s + ON_WINDOW_LEN for s in SENOLYTIC_ON_DAYS) and random.random() < 0.5:
            side_effects = "mild fatigue"

        db.add(models.CheckIn(
            day=day,
            energy=clamp(6 + bump + random.gauss(0, 1)),
            sleep=clamp(6.5 + random.gauss(0, 1)),
            mood=clamp(6.5 + bump * 0.5 + random.gauss(0, 1)),
            side_effects=side_effects,
        ))

    # Biomarkers every 14 days
    for offset in range(0, TOTAL_DAYS, 14):
        day = start + timedelta(days=offset)
        since = days_since_last_window(offset)
        crp_drop = 0.5 if since is not None and since <= 14 else 0.0
        db.add(models.Biomarker(
            name="hs-CRP", unit="mg/L",
            value=round(max(0.2, 2.2 - crp_drop + random.gauss(0, 0.3)), 2), measured_on=day))
        db.add(models.Biomarker(
            name="Fasting glucose", unit="mg/dL",
            value=round(92 + random.gauss(0, 3), 1), measured_on=day))

    db.commit()
    db.close()
    print(f"Seeded {TOTAL_DAYS} days of synthetic demo data starting {start}.")


if __name__ == "__main__":
    seed()