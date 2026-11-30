from datetime import date, datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Protocol(Base):
    """A compound the user is tracking, e.g. a senolytic cycle or a daily NAD+ precursor."""
    __tablename__ = "protocols"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    kind: Mapped[str] = mapped_column(String(20))            # "senolytic" | "nad"
    compound: Mapped[str] = mapped_column(String(100))
    dose_label: Mapped[str] = mapped_column(String(100), default="")  # free text the user types
    schedule_type: Mapped[str] = mapped_column(String(20))   # "daily" | "cycle"
    cycle_on_days: Mapped[Optional[int]] = mapped_column(default=None)   # e.g. 2
    cycle_off_days: Mapped[Optional[int]] = mapped_column(default=None)  # e.g. 26
    start_date: Mapped[date]
    active: Mapped[bool] = mapped_column(default=True)

    doses: Mapped[list["DoseLog"]] = relationship(
        back_populates="protocol", cascade="all, delete-orphan"
    )


class DoseLog(Base):
    """One logged dose. Adherence = logged doses vs. scheduled doses."""
    __tablename__ = "dose_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    protocol_id: Mapped[int] = mapped_column(ForeignKey("protocols.id"))
    taken_at: Mapped[datetime]
    note: Mapped[str] = mapped_column(Text, default="")

    protocol: Mapped[Protocol] = relationship(back_populates="doses")


class Biomarker(Base):
    """A lab value the user already has, e.g. hs-CRP or fasting glucose."""
    __tablename__ = "biomarkers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    value: Mapped[float]
    unit: Mapped[str] = mapped_column(String(30))
    measured_on: Mapped[date]


class CheckIn(Base):
    """Daily self-report, 1-10 scales."""
    __tablename__ = "check_ins"

    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[date] = mapped_column(unique=True)
    energy: Mapped[int]
    sleep: Mapped[int]
    mood: Mapped[int]
    side_effects: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")