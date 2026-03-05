from dataclasses import dataclass
from datetime import datetime


@dataclass
class VitalReading:
    timestamp: datetime
    resting_hr_bpm: float
    hrv_sdnn_ms: float
    spo2_pct: float
    step_count: int
    sleep_hours: float
