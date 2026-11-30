from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProtocolCreate(BaseModel):
    name: str
    kind: str = Field(pattern="^(senolytic|nad)$")
    compound: str
    dose_label: str = ""
    schedule_type: str = Field(pattern="^(daily|cycle)$")
    cycle_on_days: Optional[int] = None
    cycle_off_days: Optional[int] = None
    start_date: date


class ProtocolOut(ProtocolCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    active: bool


class DoseCreate(BaseModel):
    protocol_id: int
    taken_at: datetime = Field(default_factory=datetime.now)
    note: str = ""


class DoseOut(DoseCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class BiomarkerCreate(BaseModel):
    name: str
    value: float
    unit: str
    measured_on: date


class BiomarkerOut(BiomarkerCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CheckInCreate(BaseModel):
    day: date
    energy: int = Field(ge=1, le=10)
    sleep: int = Field(ge=1, le=10)
    mood: int = Field(ge=1, le=10)
    side_effects: str = ""
    notes: str = ""


class CheckInOut(CheckInCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class PhaseDay(BaseModel):
    day: date
    phase: str