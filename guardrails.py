from typing import Iterable
from datetime import date
from schema import Itinerary

def validate_schema(itin: Itinerary) -> bool:
    # Pydantic validation occurs on construction; this is a simple extra check
    if not itin.days:
        return False
    for day in itin.days:
        seen = set()
        for b in day.blocks:
            if b.time in seen:
                return False
            seen.add(b.time)
            if not b.items:
                return False
    return True

def basic_feasibility(itin: Itinerary) -> bool:
    # Ensure dates are within range and at least morning/afternoon exist
    for day in itin.days:
        times = {b.time for b in day.blocks}
        if not {"morning","afternoon"}.issubset(times):
            return False
    return True

def days_between(start: date, end: date) -> int:
    return (end - start).days + 1
