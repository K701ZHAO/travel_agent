from typing import List, Optional, Literal, Dict
from pydantic import BaseModel, Field
from datetime import date

class DateRange(BaseModel):
    start: date
    end: date

class Preference(BaseModel):
    pace: Literal["relaxed", "normal", "tight"] = "normal"
    diet: List[str] = []
    budget: Optional[Literal["low","mid","high"]] = None

class Item(BaseModel):
    name: str
    lat: float
    lon: float
    why: str
    source: Optional[str] = None

class Block(BaseModel):
    time: Literal["morning","afternoon","evening"]
    items: List[Item]

class DayPlan(BaseModel):
    date: date
    blocks: List[Block]
    weather_note: Optional[str] = None

class Itinerary(BaseModel):
    city: str
    date_range: DateRange
    preferences: Preference = Field(default_factory=Preference)
    days: List[DayPlan]
    alternatives: Dict[str, List[Item]] = Field(default_factory=dict)
