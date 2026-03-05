import random
from datetime import datetime, timedelta
from typing import List

from app.config import MedicationProfile, SCENARIO_TIME_STEP_HOURS
from app.models.dispenser import DispenserEvent


def _scheduled_time_for_step(step_start: datetime, medication: MedicationProfile) -> datetime:
    """Determine the scheduled dose time within this 8-hour window."""
    hour = step_start.hour
    if medication.frequency == "2x_daily":
        if hour < 12:
            return step_start.replace(hour=8, minute=0, second=0)
        else:
            return step_start.replace(hour=20, minute=0, second=0)
    else:
        return step_start.replace(hour=8, minute=0, second=0)


def _compartment_id(medication: MedicationProfile, step_start: datetime) -> str:
    if medication.frequency == "2x_daily":
        return "AM-1" if step_start.hour < 12 else "PM-1"
    return "AM-1"


def generate_dispenser_event(
    step_start: datetime,
    medication: MedicationProfile,
    dose_taken: bool,
) -> DispenserEvent:
    scheduled = _scheduled_time_for_step(step_start, medication)
    compartment = _compartment_id(medication, step_start)

    if dose_taken:
        offset_minutes = random.randint(0, 30)
        actual_time = scheduled + timedelta(minutes=offset_minutes)
        return DispenserEvent(
            timestamp=actual_time,
            compartment_id=compartment,
            status="opened",
            scheduled_time=scheduled,
        )
    else:
        return DispenserEvent(
            timestamp=scheduled,
            compartment_id=compartment,
            status="missed",
            scheduled_time=scheduled,
        )


def generate_baseline_dispenser_history(
    medication: MedicationProfile,
    end_time: datetime,
    days: int = 7,
) -> List[DispenserEvent]:
    """Generate `days` worth of on-time dispenser events as initial history."""
    events = []
    start = end_time - timedelta(days=days)
    current = start
    while current < end_time:
        event = generate_dispenser_event(current, medication, dose_taken=True)
        events.append(event)
        current += timedelta(hours=SCENARIO_TIME_STEP_HOURS)
    return events
